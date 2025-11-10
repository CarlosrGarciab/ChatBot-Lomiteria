"""
Configuración del bot de la Lomiteria
"""
import os
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

# Información del negocio
INFO_NEGOCIO = {
    "nombre": os.getenv("NEGOCIO_NOMBRE", "Lomiteria DyQ"),
    "horarios": {
        "lunes_sabado": os.getenv("HORARIOS_LUNES_SABADO", "19:00 hs - 23:00 hs"),
        "domingo": os.getenv("HORARIOS_DOMINGO", "Cerrado")
    },
    "direccion": os.getenv("NEGOCIO_DIRECCION", "Av. Principal 123, Local 5"),
    "telefono": os.getenv("NEGOCIO_TELEFONO", "+595986500537"),
    "email": os.getenv("NEGOCIO_EMAIL", "contacto@lomiteriadyq.com")
}

# Información de pago
INFO_PAGO = {
    "transferencia": {
        "banco": os.getenv("BANCO_NOMBRE", "Banco Continental"),
        "numero_cuenta": os.getenv("BANCO_CUENTA", "0175425209"),
        "titular": os.getenv("BANCO_TITULAR", "SANTA CRUZ RUIZ DIAZ, MARIA NOELIA"),
        "documento": os.getenv("BANCO_DOCUMENTO", "7124517"),
        "alias": os.getenv("BANCO_ALIAS", "7124517")
    },
    "metodos": ["Efectivo", "Transferencia Bancaria"]
}

# Configuración de delivery
DELIVERY = {
    "costo_envio": int(os.getenv("DELIVERY_COSTO", "5000")),
    "pedido_minimo": 0,
    "tiempo_estimado": os.getenv("DELIVERY_TIEMPO", "30-45 minutos"),
    "radio": os.getenv("DELIVERY_RADIO", "Zona de cobertura")
}

# Número de WhatsApp del cocinero (para notificaciones de pedidos)
WHATSAPP_COCINERO = os.getenv("WHATSAPP_COCINERO", "+595986500537")

# Configuración de Twilio
TWILIO_CONFIG = {
    "account_sid": os.getenv("TWILIO_ACCOUNT_SID"),
    "auth_token": os.getenv("TWILIO_AUTH_TOKEN"),
    "whatsapp_from": os.getenv("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886"),
}


def obtener_info_horarios():
    """Retorna información de horarios formateada"""
    texto = "*HORARIOS DE ATENCION*\n\n"
    texto += "Lunes a Sabado: {}\n".format(INFO_NEGOCIO['horarios']['lunes_sabado'])
    texto += "Domingos: {}\n".format(INFO_NEGOCIO['horarios']['domingo'])
    return texto


def obtener_info_pago():
    """Retorna información de métodos de pago formateada"""
    texto = "*METODOS DE PAGO*\n\n"
    texto += "Aceptamos:\n"
    for metodo in INFO_PAGO["metodos"]:
        texto += f"- {metodo}\n"
    
    texto += "\n*TRANSFERENCIA BANCARIA*\n"
    texto += f"Banco: {INFO_PAGO['transferencia']['banco']}\n"
    texto += f"Numero de Cuenta: `{INFO_PAGO['transferencia']['numero_cuenta']}`\n"
    texto += f"Alias: `{INFO_PAGO['transferencia']['alias']}`\n"
    texto += f"Titular: {INFO_PAGO['transferencia']['titular']}\n"
    texto += f"N° Documento: {INFO_PAGO['transferencia']['documento']}\n"
    
    return texto


def obtener_info_delivery():
    """Retorna información de delivery formateada"""
    texto = "*INFORMACION DE DELIVERY*\n\n"
    texto += f"Costo de envio: Gs. {DELIVERY['costo_envio']:,}\n"
    texto += f"Tiempo estimado: {DELIVERY['tiempo_estimado']}\n"
    texto += f"Cobertura: {DELIVERY['radio']}\n"
    return texto


def obtener_info_contacto():
    """Retorna información de contacto formateada"""
    texto = "*INFORMACION DE CONTACTO*\n\n"
    texto += f"{INFO_NEGOCIO['nombre']}\n"
    texto += f"Direccion: {INFO_NEGOCIO['direccion']}\n"
    texto += f"Telefono: {INFO_NEGOCIO['telefono']}\n"
    texto += f"Email: {INFO_NEGOCIO['email']}\n"
    return texto
