import flet as ft
from controllers.parqueadero import ParqueaderoController
from controllers.camara import CamaraController
from views.app import iniciar_interfaz

def main(page: ft.Page):
    ctrl = ParqueaderoController()
    camara = CamaraController()
    iniciar_interfaz(page, ctrl, camara)

if __name__ == "__main__":
    ft.app(target=main)