import json

import requests
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRectangleFlatButton
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import MDDialog
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField


class ProductCard(MDCard):
    def __init__(self, product_data, **kwargs):
        super(ProductCard, self).__init__(**kwargs)
        self.md_bg_color = (1, 0, 0, 1)
        self.orientation = 'vertical'
        self.name = MDLabel(text=f"Наименование: {product_data['_name']}")
        self.description = MDLabel(text=f"Описание: {product_data['_description']}")
        self.keywords = MDLabel(text=f"Ключевые слова: {', '.join(product_data['_keywords'])}")
        self.ratings = MDLabel(text=f"Оценка от пользователей: {product_data['_ratings']}")
        self.cost = MDLabel(text=f"Стоимость: ${product_data['_cost']}")
        self.quantity = MDLabel(text=f"Количество товара в наличии: {product_data['_quantity']}")
        self.add_widget(self.name)
        self.add_widget(self.description)
        self.add_widget(self.keywords)
        self.add_widget(self.ratings)
        self.add_widget(self.cost)
        self.add_widget(self.quantity)


class ProductApp(MDApp):
    def __init__(self, **kwargs):
        super(ProductApp, self).__init__(**kwargs)
        self.products_grid = None
        self.search_button = None
        self.keywords_field = None
        self.max_price_field = None
        self.min_price_field = None
        self.name_field = None
        self.search_layout = None
        self.layout = None
        self.base_url = 'http://127.0.0.1:5000/products'
        self.product_cards = []

    def build(self):
        self.title = 'Товары'
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "BlueGray"
        self.layout = MDBoxLayout(orientation="vertical")
        self.search_layout = MDBoxLayout(padding=10, spacing=10, size_hint=(1, None), height=300)
        self.search_layout.orientation = "vertical"
        self.name_field = MDTextField(hint_text="Наименование", mode="fill")
        self.min_price_field = MDTextField(hint_text="Минимальная стоимость", mode="fill")
        self.max_price_field = MDTextField(hint_text="Максимальная стоимость", mode="fill")
        self.keywords_field = MDTextField(hint_text="Ключевые слова (разделенные запятой)", mode="fill")
        self.search_button = MDRectangleFlatButton(text="Поиск", pos_hint={'center_x': 0.5, 'center_y': 0.5},
                                                   size_hint=(0.5, 0.1), md_bg_color=(0, 0, 0, 1),
                                                   text_color=(1, 1, 1, 1), on_release=self.search_products)
        self.search_layout.add_widget(self.name_field)
        self.search_layout.add_widget(self.min_price_field)
        self.search_layout.add_widget(self.max_price_field)
        self.search_layout.add_widget(self.keywords_field)
        self.search_layout.add_widget(self.search_button)
        self.layout.add_widget(self.search_layout)
        return self.layout

    def search_products(self, *args):
        min_price_field_text = self.min_price_field.text
        max_price_field_text = self.max_price_field.text
        name = self.name_field.text
        min_cost: float = 0
        max_cost: float = 0
        check1: bool = False
        check2: bool = False
        if min_price_field_text != '':
            check1 = True
            try:
                min_cost = float(min_price_field_text)
            except ValueError:
                self.show_error_message('Недопустимая минимальная стоимость. Пожалуйста, введите допустимое значение.')
                return
        if max_price_field_text != '':
            check2 = True
            try:
                max_cost = float(max_price_field_text)
            except ValueError:
                self.show_error_message('Недопустимая максимальная стоимость. Пожалуйста, введите допустимое значение.')
                return
        keywords = self.keywords_field.text
        params = {
            'name': name,
            'min_cost': min_cost,
            'max_cost': max_cost,
            'keyword': keywords
        }
        if name == '':
            del params['name']
        if not check1:
            del params['min_cost']
        if not check2:
            del params['max_cost']
        if keywords == '':
            del params['keyword']
        response = requests.get(self.base_url, params=params)
        data = json.loads(response.text)
        self.clear_product_cards()
        self.create_product_cards(data)

    def show_error_message(self, message_text):
        dialog = MDDialog(
            title='Ощибка',
            text=message_text,
            buttons=[
                MDRectangleFlatButton(text='Закрыть', on_release=lambda instance: self.close_dialog(dialog))
            ]
        )
        dialog.open()

    @staticmethod
    def close_dialog(dialog):
        dialog.dismiss(force=True)

    def create_product_cards(self, products):
        self.product_cards = []
        self.products_grid = MDGridLayout(cols=len(products), spacing=20, padding=20)
        self.layout.add_widget(self.products_grid)
        for product_data in products:
            product_data = json.loads(product_data)
            product_card = ProductCard(product_data)
            self.products_grid.add_widget(product_card)
            self.product_cards.append(product_card)

    def clear_product_cards(self):
        if self.products_grid is not None:
            for card in self.product_cards:
                self.products_grid.remove_widget(card)
            self.layout.remove_widget(self.products_grid)
        self.product_cards = []


if __name__ == "__main__":
    ProductApp().run()
