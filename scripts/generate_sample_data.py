"""Generate a small synthetic data set with the same files and columns as the course data.

The original CSV files belong to the course and are not in this repository.
"""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "sample_data"
CATEGORIES = {"Audio": 90, "Home": 45, "Sports": 60, "Books": 15}
USERS, PRODUCTS, ORDERS = 25, 16, 120


def write(name: str, header: list[str], rows: list[list]) -> None:
    with (OUTPUT / name).open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    rng = random.Random(7)
    OUTPUT.mkdir(exist_ok=True)
    start = datetime(2024, 1, 1, 9)
    categories = list(CATEGORIES)

    products = []
    for i in range(1, PRODUCTS + 1):
        category = (i - 1) % len(categories) + 1
        name = categories[category - 1]
        price = round(CATEGORIES[name] * rng.uniform(0.6, 1.6), 2)
        stock = rng.randrange(5, 200)
        products.append([i, f"{name} product {i}", f"Sample {name.lower()} item", price, stock, category])

    orders, items, payments, history = [], [], [], []
    for order_id in range(1, ORDERS + 1):
        when = start + timedelta(days=rng.randrange(330), hours=rng.randrange(12))
        total = 0.0
        for product in rng.sample(products, rng.randrange(1, 4)):
            quantity = rng.randrange(1, 4)
            items.append([len(items) + 1, order_id, product[0], quantity, product[3]])
            total = round(total + quantity * product[3], 2)
        status = rng.choice(["Completada", "Enviada", "Pendiente"])
        orders.append([order_id, rng.randrange(1, USERS + 1), when, total, status])
        if order_id % 15:  # a few orders have no payment recorded
            method = rng.randrange(1, 4)
            payments.append([order_id, method, total])
            history.append([len(history) + 1, order_id, method, total, when, "Pagado"])

    users = [
        [i, f"Name{i}", f"Surname{i}", 30_000_000 + i, f"user{i}@example.com", "-", start - timedelta(days=i * 9)]
        for i in range(1, USERS + 1)
    ]
    write("1.Usuarios.csv", ["UsuarioID", "Nombre", "Apellido", "DNI", "Email", "Contraseña", "FechaRegistro"], users)
    write("2.Categorias.csv", ["CategoriaID", "Nombre", "Descripcion"],
          [[i, name, f"{name} category"] for i, name in enumerate(categories, 1)])
    write("3.Productos.csv", ["ProductoID", "Nombre", "Descripcion", "Precio", "Stock", "CategoriaID"], products)
    write("4.ordenes.csv", ["OrdenID", "UsuarioID", "FechaOrden", "Total", "Estado"], orders)
    write("5.detalle_ordenes.csv", ["DetalleID", "OrdenID", "ProductoID", "Cantidad", "PrecioUnitario"], items)
    write("7.carrito.csv", ["CarritoID", "UsuarioID", "ProductoID", "Cantidad", "FechaAgregado"],
          [[1, 1, 1, 1, start]])
    write("8.metodos_pago.csv", ["MetodoPagoID", "Nombre", "Descripcion"],
          [[1, "Efectivo", "Cash"], [2, "Tarjeta", "Card"], [3, "Transferencia", "Bank transfer"]])
    write("9.ordenes_metodospago.csv", ["OrdenID", "MetodoPagoID", "MontoPagado"], payments)
    write("10.resenas_productos.csv", ["ResenaID", "UsuarioID", "ProductoID", "Calificacion", "Comentario", "Fecha"],
          [[1, 1, 1, 5, "Great", start]])
    write("11.historial_pagos.csv", ["PagoID", "OrdenID", "MetodoPagoID", "Monto", "FechaPago", "EstadoPago"], history)
    print(f"{ORDERS} orders written to {OUTPUT}")


if __name__ == "__main__":
    main()
