from sqlalchemy import ForeignKey, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship


# Modelo base
class Base(DeclarativeBase):
    pass


# Entidad Cliente
class Cliente(Base):
    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str]
    correo: Mapped[str]

    ventas: Mapped[list["Venta"]] = relationship(
        back_populates="cliente",
        cascade="all, delete-orphan",
    )


# Entidad Venta
class Venta(Base):
    __tablename__ = "ventas"

    id: Mapped[int] = mapped_column(primary_key=True)
    producto: Mapped[str]
    monto: Mapped[float]
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id"))

    cliente: Mapped["Cliente"] = relationship(back_populates="ventas")


# Crear conexión y tablas
engine = create_engine("sqlite:///ventas.db")
Base.metadata.create_all(engine)

# Registrar clientes y ventas
with Session(engine) as sesion:
    # Limpiar datos anteriores para repetir la práctica
    for venta in sesion.scalars(select(Venta)):
        sesion.delete(venta)
    for cliente in sesion.scalars(select(Cliente)):
        sesion.delete(cliente)
    sesion.flush()

    c1 = Cliente(nombre="Ana Torres", correo="ana@correo.com")
    c2 = Cliente(nombre="Carlos Ruiz", correo="carlos@correo.com")
    c3 = Cliente(nombre="Lucia Mendoza", correo="lucia@correo.com")

    c1.ventas = [
        Venta(producto="Laptop", monto=2500.0),
        Venta(producto="Mouse", monto=60.0),
    ]
    c2.ventas = [
        Venta(producto="Teclado", monto=140.0),
        Venta(producto="Monitor", monto=750.0),
    ]
    c3.ventas = [
        Venta(producto="Audífonos", monto=180.0),
    ]

    sesion.add_all([c1, c2, c3])
    sesion.commit()

# Consultar ventas por cliente y calcular totales
with Session(engine) as sesion:
    print("VENTAS POR CLIENTE")
    clientes = sesion.scalars(select(Cliente).order_by(Cliente.nombre)).all()
    for cliente in clientes:
        subtotal = sum(v.monto for v in cliente.ventas)
        print(f"\nCliente: {cliente.nombre} ({cliente.correo})")
        for v in cliente.ventas:
            print(f"  - {v.producto}: S/ {v.monto:.2f}")
        print(f"  Total del cliente: S/ {subtotal:.2f}")

    total_general = sesion.scalar(select(func.sum(Venta.monto))) or 0.0
    cantidad_ventas = sesion.scalar(select(func.count(Venta.id))) or 0

    print("\nRESUMEN GENERAL")
    print(f"Cantidad de ventas realizadas: {cantidad_ventas}")
    print(f"Total de ventas realizadas: S/ {total_general:.2f}")
