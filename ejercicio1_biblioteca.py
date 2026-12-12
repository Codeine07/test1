import sqlite3

# Conectar o crear la base de datos
conexion = sqlite3.connect("biblioteca.db")
cursor = conexion.cursor()

# Crear tabla libros
cursor.execute("""
CREATE TABLE IF NOT EXISTS libros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    autor TEXT NOT NULL,
    anio INTEGER NOT NULL,
    disponible INTEGER NOT NULL
)
""")

# Reiniciar datos para repetir la práctica
cursor.execute("DELETE FROM libros")

# 1. Registrar cinco libros
libros = [
    ("Cien años de soledad", "Gabriel García Márquez", 1967, 1),
    ("El amor en los tiempos del cólera", "Gabriel García Márquez", 1985, 1),
    ("La ciudad y los perros", "Mario Vargas Llosa", 1963, 0),
    ("Pedro Páramo", "Juan Rulfo", 1955, 1),
    ("Ficciones", "Jorge Luis Borges", 1944, 1),
]

cursor.executemany("""
INSERT INTO libros (titulo, autor, anio, disponible)
VALUES (?, ?, ?, ?)
""", libros)
conexion.commit()

# 2. Listar los libros disponibles
print("LIBROS DISPONIBLES")
cursor.execute("""
SELECT id, titulo, autor, anio
FROM libros
WHERE disponible = ?
ORDER BY titulo
""", (1,))
for libro in cursor.fetchall():
    print(libro)

# 3. Buscar por autor
autor_buscado = "Gabriel García Márquez"
print(f"\nLIBROS DE {autor_buscado.upper()}")
cursor.execute("""
SELECT id, titulo, anio, disponible
FROM libros
WHERE autor = ?
""", (autor_buscado,))
for libro in cursor.fetchall():
    print(libro)

# 4. Actualizar la disponibilidad de un libro
cursor.execute("""
UPDATE libros
SET disponible = ?
WHERE titulo = ?
""", (0, "Pedro Páramo"))
conexion.commit()
print("\nDisponibilidad actualizada para 'Pedro Páramo' (no disponible).")

# 5. Eliminar un registro
cursor.execute("""
DELETE FROM libros
WHERE titulo = ?
""", ("La ciudad y los perros",))
conexion.commit()
print("Registro eliminado: 'La ciudad y los perros'.")

# Verificar estado final de la tabla
print("\nESTADO FINAL DE LA BIBLIOTECA")
cursor.execute("""
SELECT id, titulo, autor, anio, disponible
FROM libros
ORDER BY id
""")
for libro in cursor.fetchall():
    print(libro)

conexion.close()
