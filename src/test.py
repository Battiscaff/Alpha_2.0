import flet as ft

async def main(page: ft.Page):
    page.title = "Alpha"

    async def run_alpha(e: ft.Event[ft.IconButton]):
            alpha_button.scale = 2 if alpha_button.scale == 1 else 1
            alpha_button.update()
    alpha_button = ft.IconButton(ft.Icons.CIRCLE_OUTLINED, 
                                 icon_size=150, 
                                 on_click=run_alpha,
                                 animate_scale=ft.Animation(
                                    duration=800,
                                    curve=ft.AnimationCurve.BOUNCE_OUT,
                                 ))
    alpha_button.scale = 1
    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Column(
                spacing=30,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                ft.Text("Alpha assistent", size=52, weight=ft.FontWeight.W_700, align=ft.Alignment.CENTER),
                  ft.Container(
                content=alpha_button,
                alignment=ft.Alignment.CENTER,
                ),
                ft.Text("Click the button to speak, or say 'Alpha'", size=16, weight=ft.FontWeight.W_600, align=ft.Alignment.CENTER),
            ])
        )
    )


ft.run(main)