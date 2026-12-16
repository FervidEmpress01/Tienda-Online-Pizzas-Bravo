"""Punto de entrada para desarrollo:  python ejecutar.py"""

from app import crear_app

app = crear_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
