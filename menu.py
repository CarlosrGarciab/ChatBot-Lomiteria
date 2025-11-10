"""
Menú de la Lomiteria
"""

MENU = {
    "burgers": [
        {"id": 1, "nombre": "Burger Simple", "precio": 12000, "descripcion": "Pan, doble carne, cheddar, huevo"},
        {"id": 2, "nombre": "Burger Especial", "precio": 15000, "descripcion": "Pan, doble carne, lechuga, tomate, huevo, cheddar, panceta"},
    ],
    "sandwiches_lomito": [
        {"id": 3, "nombre": "Sandwich de Lomito Simple", "precio": 15000, "descripcion": "Pan, carne, huevo, cheddar"},
        {"id": 4, "nombre": "Sandwich de Lomito Especial", "precio": 15000, "descripcion": "Pan, carne, cheddar, huevo, panceta, lechuga, tomate"},
    ],
    "lomitos": [
        {"id": 5, "nombre": "Lomito Arabe Simple", "precio": 15000, "descripcion": "Repollo, tomate, carne, pollo, salsa de ajo, salsa de choclo"},
        {"id": 6, "nombre": "Lomito Arabe Especial", "precio": 20000, "descripcion": "Pan Arabe, tomate, repollo, carne, pollo, huevo, panceta, queso muzarella"},
    ],
    "combos": [
        {"id": 7, "nombre": "Combo 1: Burger Simple + Papas Fritas", "precio": 20000, "descripcion": ""},
        {"id": 8, "nombre": "Combo 2: Burger Especial + Papas Fritas", "precio": 23000, "descripcion": ""},
        {"id": 9, "nombre": "Combo 3: Sandwich de Lomito Simple + Papas Fritas", "precio": 20000, "descripcion": ""},
        {"id": 10, "nombre": "Combo 4: Sandwich de Lomito Especial + Papas Fritas", "precio": 23000, "descripcion": ""},
        {"id": 11, "nombre": "Combo 5: Lomito Arabe Simple + Papas Fritas", "precio": 23000, "descripcion": ""},
        {"id": 12, "nombre": "Combo 6: Lomito Arabe Especial + Papas Fritas", "precio": 28000, "descripcion": ""},
    ],
    "papas": [
        {"id": 13, "nombre": "Papas Fritas 500ml (Simple o Cheddar)", "precio": 15000, "descripcion": ""},
        {"id": 14, "nombre": "Papas Fritas Especial", "precio": 18000, "descripcion": "Cebollita en vinagre con bacon"},
    ],
    "bebidas": [
        {"id": 15, "nombre": "Coca Cola 1L", "precio": 10000, "descripcion": ""},
        {"id": 16, "nombre": "Coca Cola 1/2L", "precio": 8000, "descripcion": ""},
        {"id": 17, "nombre": "Coca Cola 1.5L", "precio": 15000, "descripcion": ""},
    ]
}


def obtener_menu_texto():
    """Retorna el menú formateado como texto"""
    texto = "*MENU LOMITERIA DyQ*\n\n"
    
    # Burgers
    texto += "*BURGERS*\n"
    for item in MENU["burgers"]:
        texto += f"{item['id']}. {item['nombre']} - Gs.{item['precio']:,}\n"
    
    # Sandwiches de Lomito
    texto += "\n*SANDWICHES DE LOMITO*\n"
    for item in MENU["sandwiches_lomito"]:
        texto += f"{item['id']}. {item['nombre']} - Gs.{item['precio']:,}\n"
    
    # Lomitos Arabes
    texto += "\n*LOMITOS ARABES*\n"
    for item in MENU["lomitos"]:
        texto += f"{item['id']}. {item['nombre']} - Gs.{item['precio']:,}\n"
    
    # Combos
    texto += "\n*COMBOS*\n"
    for item in MENU["combos"]:
        nombre_corto = item['nombre'].replace('Combo ', 'C')
        texto += f"{item['id']}. {nombre_corto} - Gs.{item['precio']:,}\n"
    
    # Papas Fritas
    texto += "\n*PAPAS FRITAS*\n"
    for item in MENU["papas"]:
        texto += f"{item['id']}. {item['nombre']} - Gs.{item['precio']:,}\n"
    
    # Bebidas
    texto += "\n*BEBIDAS*\n"
    for item in MENU["bebidas"]:
        texto += f"{item['id']}. {item['nombre']} - Gs.{item['precio']:,}\n"
    
    texto += "\nEscribe los numeros para pedir\nEj: 1, 15 o 'quiero el 7'"
    
    return texto


def buscar_item_por_id(item_id):
    """Busca un item del menú por su ID"""
    for categoria in MENU.values():
        for item in categoria:
            if item['id'] == item_id:
                return item
    return None


def buscar_item_por_nombre(nombre):
    """Busca items del menú que coincidan con el nombre"""
    nombre_lower = nombre.lower()
    resultados = []
    
    for categoria in MENU.values():
        for item in categoria:
            if nombre_lower in item['nombre'].lower():
                resultados.append(item)
    
    return resultados
