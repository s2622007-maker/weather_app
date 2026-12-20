import flet as ft
import requests

AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"


def main(page: ft.Page):
    page.title = "天気予報アプリ"

    area_data = requests.get(AREA_URL).json()
    centers = area_data["centers"]
    offices = area_data["offices"]

    # 【追加】天気を表示する場所（右側）
    forecast_view = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)

    # 【追加】予報区をクリックしたときに動く関数
    def show_forecast(e):
        code = e.control.data  # クリックした行に持たせたコードを取り出す
        data = requests.get(FORECAST_URL.format(code=code)).json()

        series = data[0]["timeSeries"][0]
        dates = series["timeDefines"]

        forecast_view.controls.clear()  # 前の表示を消す
        forecast_view.controls.append(
            ft.Text(offices[code]["name"], size=24, weight=ft.FontWeight.BOLD)
        )

        for area in series["areas"]:
            forecast_view.controls.append(ft.Text(area["area"]["name"], size=18))
            for date, weather in zip(dates, area["weathers"]):
                forecast_view.controls.append(
                    ft.ListTile(
                        title=ft.Text(date[:10]),  # 先頭10文字 = 年月日
                        subtitle=ft.Text(weather),
                    )
                )
        page.update()  # 画面を更新

    # 左側：地域リスト
    area_list = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)

    for center_code, center in centers.items():
        tile = ft.ExpansionTile(
            title=ft.Text(center["name"]),
            controls=[
                ft.ListTile(
                    title=ft.Text(offices[child]["name"]),
                    data=child,               # 【追加】コードを持たせる
                    on_click=show_forecast,   # 【追加】クリック時に呼ぶ関数
                )
                for child in center["children"]
                if child in offices
            ],
        )
        area_list.controls.append(tile)

    # 【追加】左右に分けて配置
    page.add(
        ft.ResponsiveRow(
            [
                ft.Column(col={"sm": 4}, controls=[area_list], height=600),
                ft.Column(col={"sm": 8}, controls=[forecast_view], height=600),
            ]
        )
    )


ft.app(target=main)