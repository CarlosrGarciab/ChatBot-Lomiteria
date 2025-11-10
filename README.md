# Bot de WhatsApp para Lomiteria 🍔

Bot inteligente para gestionar pedidos y consultas de clientes de una lomiteria a través de WhatsApp.

## 📋 Características

- ✅ Muestra el menú completo con precios
- ✅ Recibe y procesa pedidos de clientes
- ✅ Opción de Delivery o Retiro en local
- ✅ Calcula automáticamente el costo de envío
- ✅ Envía pedidos al cocinero automáticamente
- ✅ Recibe comprobantes de pago por imagen
- ✅ Responde consultas sobre:
  - Horarios de atención
  - Métodos de pago y datos bancarios
  - Información de delivery
  - Contacto y ubicación
- ✅ Manejo inteligente de conversaciones
- ✅ Procesamiento de lenguaje natural
- ✅ Variables de entorno seguras con .env

## 🛠️ Tecnologías

- **Python 3.13+**
- **Flask**: Framework web para el servidor
- **Twilio API**: Integración con WhatsApp
- **Python-dotenv**: Manejo de variables de entorno

## 📦 Instalación

### 1. Clonar o descargar el proyecto

Ya tienes los archivos en tu carpeta `chatbot`.

### 2. Instalar dependencias

Las dependencias ya están instaladas en tu entorno virtual. Si necesitas reinstalarlas:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Configurar variables de entorno

El proyecto usa un archivo `.env` para manejar información sensible de forma segura.

1. **Copia el archivo de ejemplo:**
   ```powershell
   Copy-Item .env.example .env
   ```

2. **Edita el archivo `.env`** y actualiza las siguientes variables:

   ```env
   # Credenciales de Twilio
   TWILIO_ACCOUNT_SID=tu_account_sid_aqui
   TWILIO_AUTH_TOKEN=tu_auth_token_aqui
   TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
   
   # WhatsApp del cocinero
   WHATSAPP_COCINERO=+595986500537
   
   # Información del negocio
   NEGOCIO_NOMBRE=Lomiteria DyQ
   NEGOCIO_DIRECCION=Tu dirección
   NEGOCIO_TELEFONO=+595123456789
   NEGOCIO_EMAIL=contacto@ejemplo.com
   
   # Horarios
   HORARIOS_LUNES_SABADO=19:00 hs - 23:00 hs
   HORARIOS_DOMINGO=Cerrado
   
   # Información bancaria
   BANCO_NOMBRE=Banco Continental
   BANCO_CUENTA=0175425209
   BANCO_TITULAR=NOMBRE COMPLETO
   BANCO_DOCUMENTO=1234567
   BANCO_ALIAS=tu_alias
   
   # Delivery
   DELIVERY_COSTO=5000
   ```

### 4. Configurar Twilio

Para usar este bot necesitas una cuenta de Twilio:

1. **Crear cuenta gratuita en Twilio:**
   - Ve a https://www.twilio.com/try-twilio
   - Regístrate (obtienes $15 USD de crédito gratis)

2. **Configurar WhatsApp Sandbox:**
   - En el dashboard de Twilio, ve a: Messaging > Try it out > Send a WhatsApp message
   - Sigue las instrucciones para conectar tu WhatsApp al sandbox de Twilio
   - Anota tu número de WhatsApp Sandbox (ej: +14155238886)

3. **Obtener credenciales:**
   - En el dashboard, copia tu `Account SID` y `Auth Token`
   - Actualiza estos valores en tu archivo `.env`

### 5. Personalizar el menú

Edita `menu.py` para personalizar:
- Platos del menú
- Precios
- Descripciones

## 🚀 Uso

### Iniciar el bot localmente

```powershell
.\.venv\Scripts\python.exe main.py
```

El servidor se iniciará en `http://localhost:5000`

### Exponer el bot a internet

Para que Twilio pueda enviar mensajes a tu bot, necesitas exponer tu servidor local a internet. Usa **ngrok**:

1. **Descargar ngrok:**
   - Ve a https://ngrok.com/download
   - Descarga e instala ngrok

2. **Ejecutar ngrok:**
   ```powershell
   ngrok http 5000
   ```

3. **Copiar la URL:**
   - ngrok te dará una URL pública (ej: `https://abc123.ngrok.io`)

4. **Configurar webhook en Twilio:**
   - Ve a Twilio Console > Messaging > Settings > WhatsApp Sandbox Settings
   - En "When a message comes in", pega: `https://abc123.ngrok.io/webhook`
   - Guarda los cambios

### Probar el bot

1. Envía un mensaje de WhatsApp al número del sandbox de Twilio
2. Primero, debes enviar el código de activación que te muestra Twilio (ej: "join <palabra-clave>")
3. Luego, envía "hola" para iniciar la conversación con el bot

## 💬 Comandos del bot

El bot entiende lenguaje natural. Puedes escribir:

- **Ver menú:** "menu", "que tienen", "opciones", "carta"
- **Hacer pedido:** "quiero pedir", "quiero el 1 y el 8", "1, 2, 10"
- **Ver pedido:** "ver pedido", "mi pedido", "pedido actual"
- **Remover items:** "remover 5", "quitar 3", "sacar el 7"
- **Confirmar:** "si", "confirmar", "ok", "dale"
- **Cancelar:** "no", "cancelar"
- **Horarios:** "horarios", "que hora abren", "hasta que hora"
- **Pagos:** "cuenta", "transferencia", "alias", "datos bancarios"
- **Delivery:** "delivery", "envío", "entregan a domicilio", "costo de envío"
- **Contacto:** "contacto", "dirección", "donde están", "ubicación"
- **Ayuda:** "ayuda", "que puedes hacer", "comandos"

### Flujo de pedido:

1. Cliente pide ver el menú
2. Cliente selecciona items (ej: "1, 5, 15")
3. Bot muestra resumen y pide confirmación
4. Cliente confirma
5. Bot pregunta: ¿Delivery o Retiro?
6. Si Delivery: pide dirección (+ Gs. 5,000)
7. Si Retiro: salta a método de pago
8. Bot pregunta método de pago: Efectivo o Transferencia
9. Si Efectivo: confirma pedido inmediatamente
10. Si Transferencia: muestra datos y espera comprobante
11. Bot envía pedido al cocinero por WhatsApp

## 📁 Estructura del proyecto

```
chatbot/
│
├── main.py              # Servidor Flask y lógica principal del bot
├── menu.py              # Definición del menú y funciones relacionadas
├── config.py            # Configuración del negocio (carga desde .env)
├── requirements.txt     # Dependencias del proyecto
├── README.md           # Este archivo
├── TAREAS_PENDIENTES.txt # Lista de mejoras y tareas futuras
│
├── .env                # Variables de entorno (NUNCA subir a Git)
├── .env.example        # Plantilla de ejemplo para .env
├── .gitignore          # Archivos ignorados por Git
│
├── .venv/              # Entorno virtual de Python
└── logs/               # Carpeta para archivos de log
```

## 🔧 Modo de desarrollo vs Producción

### Desarrollo (local)
- Usa ngrok para exponer tu servidor
- Perfecto para pruebas
- Fácil de depurar

### Producción
Para llevar el bot a producción, considera:

1. **Hosting:**
   - Heroku (gratuito con limitaciones)
   - Railway
   - PythonAnywhere
   - AWS/Azure/Google Cloud

2. **Base de datos:**
   - Actualmente usa diccionarios en memoria
   - Para producción, usa PostgreSQL, MongoDB, etc.

3. **Variables de entorno:**
   - Usa archivos `.env` para credenciales
   - Nunca subas credenciales a GitHub

4. **Logs:**
   - Implementa logging profesional
   - Monitorea errores

## 🔐 Seguridad

⚠️ **IMPORTANTE:**
- ✅ El archivo `.env` ya está en `.gitignore` (protegido)
- ❌ **NUNCA** compartas tus credenciales de Twilio
- ❌ **NUNCA** subas el archivo `.env` a GitHub
- ✅ Usa el archivo `.env.example` como plantilla para otros
- ✅ En producción, configura variables de entorno en el servidor

### Métodos de pago aceptados:

1. **Efectivo:** El cliente paga al recibir el pedido
2. **Transferencia Bancaria:** 
   - Banco: Banco Continental
   - Cuenta: 0175425209
   - Titular: SANTA CRUZ RUIZ DIAZ, MARIA NOELIA
   - Documento: 7124517
   - Alias: 7124517

### Información de delivery:

- **Costo de envío:** Gs. 5,000 (se suma al total del pedido)
- **Tiempo estimado:** 30-45 minutos para delivery
- **Tiempo de retiro:** 20-30 minutos para retiro en local
- **Cobertura:** Zona de cobertura definida

### Horarios de atención:

- **Lunes a Sábado:** 19:00 hs - 23:00 hs
- **Domingos:** Cerrado

## 📝 Personalización

### Agregar nuevos platos al menú

Edita `menu.py` y agrega items al diccionario `MENU`:

```python
"lomitos": [
    {"id": 18, "nombre": "Lomito BBQ", "precio": 25000, "descripcion": "Con salsa barbacoa"}
]
```

### Modificar información del negocio

Edita el archivo `.env` para cambiar:
- Horarios de atención
- Datos bancarios
- Costo de delivery
- Información de contacto

### Agregar nuevas funcionalidades

Edita `main.py` y agrega nuevas intenciones en la función `detectar_intencion()` y sus handlers en `procesar_mensaje()`.

## 🐛 Solución de problemas

### El bot no responde
- Verifica que el servidor esté corriendo
- Verifica que ngrok esté activo
- Revisa que la URL del webhook en Twilio sea correcta

### Error de credenciales de Twilio
- Verifica que hayas copiado correctamente el Account SID y Auth Token
- Asegúrate de que las credenciales estén en `config.py`

### El cocinero no recibe los pedidos
- Verifica el número de WhatsApp del cocinero en `config.py`
- El número debe estar registrado en el sandbox de Twilio

## 📞 Soporte

Para preguntas o problemas, puedes:
- Revisar la documentación de Twilio: https://www.twilio.com/docs/whatsapp
- Documentación de Flask: https://flask.palletsprojects.com/

## 📄 Licencia

Este proyecto es de código abierto y está disponible para uso personal y comercial.

## 🎉 ¡Listo!

Tu bot de WhatsApp para lomiteria está completo. ¡Disfruta automatizando tu negocio! 🍔🤖
