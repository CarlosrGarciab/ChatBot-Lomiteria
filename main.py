"""
Bot de WhatsApp para Lomiteria
Maneja pedidos y consultas de clientes
"""

from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
import re
from datetime import datetime, timedelta
import json
import os

from menu import obtener_menu_texto, buscar_item_por_id, buscar_item_por_nombre
from config import (
    obtener_info_horarios, obtener_info_pago, obtener_info_delivery,
    obtener_info_contacto, TWILIO_CONFIG, WHATSAPP_COCINERO, DELIVERY
)

app = Flask(__name__)

# Almacenamiento simple de sesiones (en producción usar base de datos)
sesiones_clientes = {}

# Configuración de timeout de sesiones (en minutos)
TIMEOUT_SESION = 30


class SesionCliente:
    """Maneja el estado de la conversación con cada cliente"""
    
    def __init__(self, telefono):
        self.telefono = telefono
        self.estado = "inicial"  # inicial, seleccionando, confirmando, esperando_tipo_entrega, esperando_direccion, esperando_metodo_pago, esperando_comprobante
        self.pedido_actual = []
        self.total = 0.0
        self.ultimo_mensaje = datetime.now()
        self.tipo_entrega = None  # 'delivery' o 'retiro'
        self.direccion_entrega = None
        self.comprobante_url = None
        self.metodo_pago = None
    
    def agregar_item(self, item_id, cantidad=1):
        """Agrega un item al pedido"""
        item = buscar_item_por_id(item_id)
        if item:
            self.pedido_actual.append({
                "item": item,
                "cantidad": cantidad
            })
            self.total += item['precio'] * cantidad
            return True
        return False
    
    def remover_item(self, item_id):
        """Remueve un item del pedido por su ID"""
        for i, pedido_item in enumerate(self.pedido_actual):
            if pedido_item['item']['id'] == item_id:
                # Restar del total
                self.total -= pedido_item['item']['precio'] * pedido_item['cantidad']
                # Remover el item
                self.pedido_actual.pop(i)
                return True
        return False
    
    def obtener_resumen_pedido(self, incluir_delivery=False):
        """Retorna un resumen del pedido actual"""
        if not self.pedido_actual:
            return "No hay items en tu pedido."
        
        texto = "*TU PEDIDO:*\n\n"
        for pedido_item in self.pedido_actual:
            item = pedido_item['item']
            cantidad = pedido_item['cantidad']
            subtotal = item['precio'] * cantidad
            texto += f"- {cantidad}x {item['nombre']} - Gs. {subtotal:,}\n"
        
        # Mostrar subtotal si hay delivery
        if incluir_delivery and self.tipo_entrega == 'Delivery':
            texto += f"\nSubtotal: Gs. {self.total:,}\n"
            texto += f"Delivery: Gs. {DELIVERY['costo_envio']:,}\n"
            total_con_delivery = self.total + DELIVERY['costo_envio']
            texto += f"\n*TOTAL: Gs. {total_con_delivery:,}*\n"
        else:
            texto += f"\n*TOTAL: Gs. {self.total:,}*\n"
        
        return texto
    
    def obtener_total_final(self):
        """Retorna el total final incluyendo delivery si aplica"""
        if self.tipo_entrega == 'Delivery':
            return self.total + DELIVERY['costo_envio']
        return self.total
    
    def limpiar_pedido(self):
        """Limpia el pedido actual"""
        self.pedido_actual = []
        self.total = 0.0
        self.tipo_entrega = None
        self.direccion_entrega = None
        self.comprobante_url = None
        self.metodo_pago = None


def limpiar_sesiones_inactivas():
    """Limpia sesiones que han estado inactivas por más de TIMEOUT_SESION minutos"""
    ahora = datetime.now()
    sesiones_a_eliminar = []
    
    for telefono, sesion in sesiones_clientes.items():
        tiempo_inactivo = ahora - sesion.ultimo_mensaje
        if tiempo_inactivo > timedelta(minutes=TIMEOUT_SESION):
            sesiones_a_eliminar.append(telefono)
    
    for telefono in sesiones_a_eliminar:
        del sesiones_clientes[telefono]
    
    return len(sesiones_a_eliminar)


def obtener_sesion(telefono):
    """Obtiene o crea una sesión para un cliente"""
    # Limpiar sesiones inactivas cada vez que se crea/obtiene una sesión
    limpiar_sesiones_inactivas()
    
    if telefono not in sesiones_clientes:
        sesiones_clientes[telefono] = SesionCliente(telefono)
    else:
        # Actualizar timestamp
        sesiones_clientes[telefono].ultimo_mensaje = datetime.now()
    
    return sesiones_clientes[telefono]


def validar_direccion(direccion):
    """Valida que la dirección tenga un mínimo de caracteres"""
    if not direccion or len(direccion.strip()) < 10:
        return False, "La dirección debe tener al menos 10 caracteres. Por favor, proporciona una dirección completa."
    return True, ""


def validar_item_menu(item_id):
    """Valida que un item exista en el menú"""
    item = buscar_item_por_id(item_id)
    if not item:
        return False, f"El item #{item_id} no existe en el menú."
    return True, ""


def extraer_numeros_pedido(texto):
    """Extrae los números de items del mensaje del cliente"""
    # Buscar todos los números en el mensaje
    numeros = re.findall(r'\b\d+\b', texto)
    return [int(n) for n in numeros if 1 <= int(n) <= 17]


def detectar_intencion(mensaje):
    """Detecta la intención del mensaje del usuario"""
    mensaje_lower = mensaje.lower()
    
    # Palabras clave para diferentes intenciones
    if any(palabra in mensaje_lower for palabra in ['hola', 'buenos días', 'buenas tardes', 'buenas noches', 'hey', 'holi']):
        return 'saludo'
    
    if any(palabra in mensaje_lower for palabra in ['menú', 'menu', 'carta', 'que tienen', 'qué tienen', 'opciones']):
        return 'menu'
    
    if any(palabra in mensaje_lower for palabra in ['horario', 'horarios', 'que hora', 'qué hora', 'abren', 'cierran', 'abierto']):
        return 'horarios'
    
    if any(palabra in mensaje_lower for palabra in ['cuenta', 'cbu', 'transferencia', 'alias', 'pago', 'pagar']):
        return 'pago'
    
    if any(palabra in mensaje_lower for palabra in ['delivery', 'envío', 'envio', 'domicilio', 'entregan']):
        return 'delivery'
    
    if any(palabra in mensaje_lower for palabra in ['contacto', 'teléfono', 'telefono', 'dirección', 'direccion', 'dónde', 'donde están']):
        return 'contacto'
    
    if any(palabra in mensaje_lower for palabra in ['pedido', 'pedir', 'quiero', 'comprar', 'ordenar']):
        return 'pedido'
    
    if any(palabra in mensaje_lower for palabra in ['confirmar', 'si', 'sí', 'confirmo', 'ok', 'dale', 'listo']):
        return 'confirmar'
    
    if any(palabra in mensaje_lower for palabra in ['cancelar', 'no', 'borrar', 'eliminar']):
        return 'cancelar'
    
    if any(palabra in mensaje_lower for palabra in ['remover', 'quitar', 'sacar', 'eliminar item']):
        return 'remover'
    
    if any(palabra in mensaje_lower for palabra in ['ver pedido', 'mi pedido', 'pedido actual', 'que pedi']):
        return 'ver_pedido'
    
    if any(palabra in mensaje_lower for palabra in ['ayuda', 'help', 'comandos', 'que puedes', 'qué puedes']):
        return 'ayuda'
    
    # Si tiene números, probablemente es un pedido
    if re.search(r'\d+', mensaje):
        return 'pedido'
    
    return 'desconocido'


def generar_mensaje_ayuda():
    """Genera mensaje de ayuda con opciones disponibles"""
    texto = "*EN QUE PUEDO AYUDARTE?*\n\n"
    texto += "Puedo ayudarte con:\n\n"
    texto += "- Ver el *menu*\n"
    texto += "- Hacer un *pedido*\n"
    texto += "- *Ver pedido* actual\n"
    texto += "- *Remover* items del pedido\n"
    texto += "- Ver *horarios*\n"
    texto += "- Informacion de *pago*\n"
    texto += "- Info de *delivery*\n"
    texto += "- *Contacto* y ubicacion\n\n"
    texto += "Ejemplos:\n"
    texto += "- 'menu'\n"
    texto += "- 'ver pedido'\n"
    texto += "- 'remover 5'\n"
    return texto


def enviar_pedido_cocinero(sesion, telefono_cliente):
    """Envía el pedido al cocinero por WhatsApp"""
    try:
        client = Client(TWILIO_CONFIG['account_sid'], TWILIO_CONFIG['auth_token'])
        
        mensaje = f"*NUEVO PEDIDO*\n\n"
        mensaje += f"Cliente: {telefono_cliente}\n"
        mensaje += f"Hora: {datetime.now().strftime('%H:%M')}\n"
        
        if sesion.tipo_entrega:
            mensaje += f"Tipo: {sesion.tipo_entrega}\n"
        
        if sesion.direccion_entrega:
            mensaje += f"Direccion: {sesion.direccion_entrega}\n"
        
        if sesion.metodo_pago:
            mensaje += f"Metodo de pago: {sesion.metodo_pago}\n"
        
        mensaje += "\n"
        mensaje += sesion.obtener_resumen_pedido(incluir_delivery=True)
        
        # Enviar mensaje principal
        msg = client.messages.create(
            from_=TWILIO_CONFIG['whatsapp_from'],
            body=mensaje,
            to=f'whatsapp:{WHATSAPP_COCINERO}'
        )
        
        # Si hay comprobante, enviarlo en un mensaje separado
        if sesion.comprobante_url:
            client.messages.create(
                from_=TWILIO_CONFIG['whatsapp_from'],
                body=f"Comprobante de pago del pedido de {telefono_cliente}",
                media_url=[sesion.comprobante_url],
                to=f'whatsapp:{WHATSAPP_COCINERO}'
            )
        
        print(f"[INFO] Pedido enviado al cocinero - Cliente: {telefono_cliente}")
        return True
    except Exception as e:
        print(f"[ERROR] Error enviando pedido al cocinero: {e}")
        return False


def procesar_mensaje(mensaje, telefono):
    """Procesa el mensaje del cliente y genera una respuesta"""
    sesion = obtener_sesion(telefono)
    
    # Primero verificar si está en estados especiales que esperan entrada específica
    
    # Recibir tipo de entrega
    if sesion.estado == 'esperando_tipo_entrega':
        mensaje_lower = mensaje.lower()
        
        if '1' in mensaje or 'delivery' in mensaje_lower or 'envio' in mensaje_lower or 'envío' in mensaje_lower:
            sesion.tipo_entrega = 'Delivery'
            sesion.estado = 'esperando_direccion'
            return "Por favor envia tu *direccion de entrega*:"
        
        elif '2' in mensaje or 'retiro' in mensaje_lower or 'buscar' in mensaje_lower or 'recoger' in mensaje_lower:
            sesion.tipo_entrega = 'Retiro en local'
            sesion.direccion_entrega = None
            sesion.estado = 'esperando_metodo_pago'
            
            respuesta = "*Como deseas pagar?*\n\n"
            respuesta += "1. Efectivo\n"
            respuesta += "2. Transferencia\n\n"
            respuesta += "Escribe el numero o el metodo."
            return respuesta
        else:
            return "Por favor, elige una opcion:\n1. Delivery\n2. Retiro en local"
    
    # Recibir dirección
    if sesion.estado == 'esperando_direccion':
        # Validar dirección
        valida, error = validar_direccion(mensaje)
        if not valida:
            return error
        
        sesion.direccion_entrega = mensaje
        sesion.estado = 'esperando_metodo_pago'
        
        respuesta = f"Direccion registrada: {mensaje}\n\n"
        respuesta += "*Como deseas pagar?*\n\n"
        respuesta += "1. Efectivo\n"
        respuesta += "2. Transferencia\n\n"
        respuesta += "Escribe el numero o el metodo."
        return respuesta
    
    # Recibir método de pago
    if sesion.estado == 'esperando_metodo_pago':
        mensaje_lower = mensaje.lower()
        
        if '1' in mensaje or 'efectivo' in mensaje_lower:
            sesion.metodo_pago = 'Efectivo'
            # Enviar pedido directamente
            if enviar_pedido_cocinero(sesion, telefono):
                respuesta = "*PEDIDO CONFIRMADO!*\n\n"
                respuesta += sesion.obtener_resumen_pedido(incluir_delivery=True)
                respuesta += f"\nTipo: {sesion.tipo_entrega}\n"
                if sesion.direccion_entrega:
                    respuesta += f"Direccion: {sesion.direccion_entrega}\n"
                respuesta += f"Pago: {sesion.metodo_pago}\n\n"
                respuesta += "Tu pedido ha sido enviado a la cocina.\n"
                if sesion.tipo_entrega == 'Delivery':
                    respuesta += "Tiempo estimado: 30-45 minutos\n\n"
                else:
                    respuesta += "Tiempo estimado: 20-30 minutos\n\n"
                respuesta += "Gracias por tu preferencia!"
            else:
                respuesta = "*PEDIDO RECIBIDO*\n\n"
                respuesta += "Nos comunicaremos contigo para confirmar."
            
            sesion.limpiar_pedido()
            sesion.estado = 'inicial'
            return respuesta
            
        elif '2' in mensaje or 'transferencia' in mensaje_lower:
            sesion.metodo_pago = 'Transferencia'
            sesion.estado = 'esperando_comprobante'
            respuesta = obtener_info_pago()
            respuesta += "\n\nUna vez realizada la transferencia, *envia la foto del comprobante*."
            return respuesta
        else:
            return "Por favor, elige un metodo de pago:\n1. Efectivo\n2. Transferencia"
    
    # Si está esperando comprobante pero envió texto, recordarle
    if sesion.estado == 'esperando_comprobante':
        return "Estoy esperando la foto del comprobante de pago.\nPor favor, envia la imagen del comprobante.\n\nSi deseas cancelar, escribe 'cancelar'."
    
    # Ahora sí, detectar intención para otros casos
    intencion = detectar_intencion(mensaje)
    
    # Saludo inicial
    if intencion == 'saludo' and sesion.estado == 'inicial':
        respuesta = f"Hola! Bienvenido a *Lomiteria DyQ*\n\n"
        respuesta += "En que puedo ayudarte hoy?\n\n"
        respuesta += "Escribe *'menu'* para ver nuestros productos\n"
        respuesta += "o *'ayuda'* para ver todas las opciones."
        return respuesta
    
    # Mostrar menú
    if intencion == 'menu':
        sesion.estado = 'seleccionando'
        return obtener_menu_texto()
    
    # Información de horarios
    if intencion == 'horarios':
        return obtener_info_horarios()
    
    # Información de pago
    if intencion == 'pago':
        return obtener_info_pago()
    
    # Información de delivery
    if intencion == 'delivery':
        return obtener_info_delivery()
    
    # Información de contacto
    if intencion == 'contacto':
        return obtener_info_contacto()
    
    # Ayuda
    if intencion == 'ayuda':
        return generar_mensaje_ayuda()
    
    # Ver pedido actual
    if intencion == 'ver_pedido':
        if sesion.estado in ['confirmando', 'esperando_tipo_entrega', 'esperando_direccion', 'esperando_metodo_pago'] and sesion.pedido_actual:
            respuesta = sesion.obtener_resumen_pedido()
            if sesion.tipo_entrega:
                respuesta += f"\nTipo: {sesion.tipo_entrega}"
            if sesion.direccion_entrega:
                respuesta += f"\nDireccion: {sesion.direccion_entrega}"
            return respuesta
        else:
            return "No tienes un pedido activo. Escribe *'menu'* para ver las opciones."
    
    # Procesar pedido
    if intencion == 'pedido':
        numeros = extraer_numeros_pedido(mensaje)
        
        if not numeros:
            respuesta = "No pude entender tu pedido.\n\n"
            respuesta += "Por favor, envia los numeros de los items que deseas.\n"
            respuesta += "Ejemplo: '1, 15' o 'Quiero el 7 y el 16'\n\n"
            respuesta += "Escribe *'menu'* para ver el menu completo."
            return respuesta
        
        # Agregar items al pedido
        items_agregados = 0
        for num in numeros:
            if sesion.agregar_item(num):
                items_agregados += 1
        
        if items_agregados == 0:
            return "No pude encontrar esos items en el menu. Por favor verifica los numeros."
        
        sesion.estado = 'confirmando'
        respuesta = f"Items agregados!\n\n"
        respuesta += sesion.obtener_resumen_pedido()
        respuesta += "\n\nDeseas confirmar tu pedido? (si/no)\n"
        respuesta += "Agregar mas: escribe numeros\n"
        respuesta += "Remover item: 'remover #' (ej: remover 5)"
        return respuesta
    
    # Remover items del pedido
    if intencion == 'remover' and sesion.estado == 'confirmando':
        numeros = extraer_numeros_pedido(mensaje)
        
        if not numeros:
            respuesta = "Para remover items, escribe: 'remover' seguido del numero.\n"
            respuesta += "Ejemplo: 'remover 5' o 'quitar 3'\n\n"
            respuesta += sesion.obtener_resumen_pedido()
            return respuesta
        
        items_removidos = []
        for num in numeros:
            if sesion.remover_item(num):
                items_removidos.append(num)
        
        if items_removidos:
            respuesta = f"Items removidos: {', '.join(map(str, items_removidos))}\n\n"
            if sesion.pedido_actual:
                respuesta += sesion.obtener_resumen_pedido()
                respuesta += "\n\nDeseas confirmar? (si/no)\n"
                respuesta += "O continua agregando/removiendo items."
            else:
                respuesta += "Tu pedido esta vacio. Escribe *'menu'* para ver opciones."
                sesion.estado = 'inicial'
        else:
            respuesta = "No pude encontrar esos items en tu pedido.\n\n"
            respuesta += sesion.obtener_resumen_pedido()
            respuesta += "\n\nDeseas confirmar? (si/no)"
        
        return respuesta
    
    # Confirmar pedido
    if intencion == 'confirmar' and sesion.estado == 'confirmando':
        if not sesion.pedido_actual:
            return "No tienes items en tu pedido. Escribe *'menu'* para ver las opciones."
        
        # Preguntar tipo de entrega
        sesion.estado = 'esperando_tipo_entrega'
        respuesta = "Perfecto! Como deseas recibir tu pedido?\n\n"
        respuesta += "1. Delivery (envio a domicilio - Gs. 5.000)\n"
        respuesta += "2. Retiro en local\n\n"
        respuesta += "Escribe el numero o el tipo de entrega."
        return respuesta
    
    # Cancelar pedido
    if intencion == 'cancelar' and sesion.estado in ['confirmando', 'esperando_tipo_entrega', 'esperando_direccion', 'esperando_metodo_pago']:
        sesion.limpiar_pedido()
        sesion.estado = 'inicial'
        return "Pedido cancelado. Si deseas hacer un nuevo pedido, escribe *'menu'*"
    
    # Respuesta por defecto
    respuesta = "No estoy seguro de entender.\n\n"
    respuesta += generar_mensaje_ayuda()
    return respuesta


@app.route('/webhook', methods=['POST'])
def webhook():
    """Endpoint que recibe los mensajes de WhatsApp"""
    # Obtener el mensaje entrante
    mensaje_entrante = request.values.get('Body', '').strip()
    telefono = request.values.get('From', '')
    
    print(f"\n[📨 MENSAJE RECIBIDO]")
    print(f"  De: {telefono}")
    print(f"  Mensaje: {mensaje_entrante[:50]}..." if len(mensaje_entrante) > 50 else f"  Mensaje: {mensaje_entrante}")
    
    # Verificar si hay imágenes adjuntas
    num_media = int(request.values.get('NumMedia', 0))
    media_url = None
    
    if num_media > 0:
        media_url = request.values.get('MediaUrl0', '')
        media_type = request.values.get('MediaContentType0', '')
    
    # Obtener sesión del cliente
    sesion = obtener_sesion(telefono)
    
    # Si está esperando comprobante y envió una imagen
    if sesion.estado == 'esperando_comprobante' and media_url:
        sesion.comprobante_url = media_url
        
        # Enviar pedido al cocinero con el comprobante
        if enviar_pedido_cocinero(sesion, telefono):
            respuesta_texto = "*PEDIDO CONFIRMADO!*\n\n"
            respuesta_texto += sesion.obtener_resumen_pedido(incluir_delivery=True)
            respuesta_texto += f"\nTipo: {sesion.tipo_entrega}\n"
            if sesion.direccion_entrega:
                respuesta_texto += f"Direccion: {sesion.direccion_entrega}\n"
            respuesta_texto += f"Pago: {sesion.metodo_pago}\n\n"
            respuesta_texto += "Comprobante recibido!\n"
            respuesta_texto += "Tu pedido ha sido enviado a la cocina.\n"
            if sesion.tipo_entrega == 'Delivery':
                respuesta_texto += "Tiempo estimado: 30-45 minutos\n\n"
            else:
                respuesta_texto += "Tiempo estimado: 20-30 minutos\n\n"
            respuesta_texto += "Gracias por tu preferencia!"
        else:
            respuesta_texto = "*PEDIDO RECIBIDO*\n\n"
            respuesta_texto += "Comprobante recibido. Nos comunicaremos contigo para confirmar."
        
        # Limpiar el pedido
        sesion.limpiar_pedido()
        sesion.estado = 'inicial'
    else:
        # Procesar mensaje de texto normal
        respuesta_texto = procesar_mensaje(mensaje_entrante, telefono)
    
    # Crear respuesta
    resp = MessagingResponse()
    resp.message(respuesta_texto)
    
    return str(resp)


@app.route('/')
def home():
    """Página de inicio"""
    return """
    <h1>Bot de WhatsApp - Lomiteria DyQ</h1>
    <p>El bot está funcionando correctamente.</p>
    <p>Configurado para recibir mensajes en: /webhook</p>
    """


if __name__ == '__main__':
    # Crear directorio para logs si no existe
    os.makedirs('logs', exist_ok=True)
    
    print("="*60)
    print("🤖 BOT DE WHATSAPP - LOMITERIA DyQ")
    print("="*60)
    print(f"📅 Fecha de inicio: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"⏰ Timeout de sesiones: {TIMEOUT_SESION} minutos")
    print(f"📱 WhatsApp Cocinero: {WHATSAPP_COCINERO}")
    print(f"🚚 Costo de Delivery: Gs. {DELIVERY['costo_envio']:,}")
    print("="*60)
    print("✅ Bot listo para recibir mensajes...")
    print("🌐 Webhook disponible en: http://localhost:5000/webhook")
    print("="*60)
    
    # Ejecutar el servidor Flask
    app.run(debug=True, port=5000)
