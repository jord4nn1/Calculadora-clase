import os
import re
from datetime import datetime

from kivy.core.window import Window
from kivy.lang import Builder
from kivy.metrics import sp
from kivy.properties import ListProperty, NumericProperty, StringProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager, SlideTransition
from kivy.utils import get_color_from_hex as hexcolor
from kivy.utils import platform

from kivymd.app import MDApp
from kivymd.icon_definitions import md_icons

from engine import CalcError, evaluar


BG = "#0F0E17"
SURFACE = "#1B1930"
KEY_NUM = "#262240"
KEY_FUNC = "#343055"
KEY_OP = "#6C4DF6"
KEY_EQ = "#F2C078"
TEXT = "#F4F1FF"
MUTED = "#8E88B0"
ACCENT_SOFT = "#CDBBFF"
TEXT_DARK = "#1A1426"

OPERADORES = "+−×÷^"

TECLAS = [
    [("C", "func"), ("⌫", "func"), ("%", "func"), ("÷", "op")],
    [("(", "func"), (")", "func"), ("√", "func"), ("×", "op")],
    [("7", "num"), ("8", "num"), ("9", "num"), ("−", "op")],
    [("4", "num"), ("5", "num"), ("6", "num"), ("+", "op")],
    [("1", "num"), ("2", "num"), ("3", "num"), ("^", "op")],
    [("±", "func"), ("0", "num"), (".", "num"), ("=", "eq")],
]


def icono(nombre):
    return md_icons.get(nombre, "?")


class RoundButton(ButtonBehavior, Label):

    bg_color = ListProperty([0.2, 0.2, 0.2, 1])
    radius = NumericProperty(24)


class RoundCard(BoxLayout):
    pass


class HistoryItem(ButtonBehavior, BoxLayout):

    expr = StringProperty("")
    result = StringProperty("")
    hora = StringProperty("")


class CalcScreen(Screen):
    main_text = StringProperty("0")
    sub_text = StringProperty("")
    main_size = NumericProperty(sp(54))

    def __init__(self, **kwargs):
        self.expr = ""
        self.just_evaluated = False
        self.ultima_expr = ""
        super().__init__(**kwargs)


    def on_kv_post(self, base_widget):
        self.ids.btn_historial.text = icono("history")
        colores = {
            "num": (hexcolor(KEY_NUM), hexcolor(TEXT)),
            "func": (hexcolor(KEY_FUNC), hexcolor(ACCENT_SOFT)),
            "op": (hexcolor(KEY_OP), hexcolor("#FFFFFF")),
            "eq": (hexcolor(KEY_EQ), hexcolor(TEXT_DARK)),
        }
        for fila in TECLAS:
            for tecla, tipo in fila:
                fondo, texto = colores[tipo]
                boton = RoundButton(
                    text=tecla,
                    bg_color=fondo,
                    color=texto,
                    radius=28,
                    bold=tipo in ("op", "eq"),
                )
                if tecla == "⌫":
                    boton.font_name = "Icons"
                    boton.text = icono("backspace-outline")
                boton.bind(on_release=lambda _b, t=tecla: self.press(t))
                self.ids.keypad.add_widget(boton)
        self.refresh()


    @staticmethod
    def _ultimo_numero(expr):
        return re.search(r"(\d*\.?\d*)$", expr).group(1)

    def press(self, tecla):
        e = self.expr

        if tecla == "C":
            self.expr = ""
            self.just_evaluated = False
            self.refresh()
            return

        if tecla == "=":
            self.calcular()
            return

        if tecla == "⌫":
            self.just_evaluated = False
            if e.endswith("√("):
                e = e[:-2]
            else:
                e = e[:-1]
            self.expr = e
            self.refresh()
            return

        if tecla == "±":
            self.cambiar_signo()
            return


        if self.just_evaluated:
            if tecla in OPERADORES or tecla in "%)":
                self.just_evaluated = False
            else:
                self.expr = ""
                e = ""
                self.just_evaluated = False

        if tecla.isdigit():
            if self._ultimo_numero(e) == "0":
                e = e[:-1]
            e += tecla

        elif tecla == ".":
            actual = self._ultimo_numero(e)
            if "." in actual:
                return
            if actual == "":
                e += "0"
            e += "."

        elif tecla in OPERADORES:
            if e == "":
                if tecla == "−":
                    e = "−"
                else:
                    return
            elif e[-1] == "(":
                if tecla == "−":
                    e += "−"
                else:
                    return
            elif e == "−":
                return
            elif e[-1] in OPERADORES:
                if tecla == "−" and e[-1] in "×÷^":
                    e += "−"
                else:
                    e = e.rstrip(OPERADORES) + tecla
            else:
                e += tecla

        elif tecla == "(":
            e += "("

        elif tecla == ")":
            if e.count("(") > e.count(")") and e and (e[-1].isdigit() or e[-1] in ")%π"):
                e += ")"
            else:
                return

        elif tecla == "√":
            e += "√("

        elif tecla == "%":
            if e and (e[-1].isdigit() or e[-1] == ")"):
                e += "%"
            else:
                return

        self.expr = e
        self.refresh()

    def cambiar_signo(self):
        e = self.expr
        if re.fullmatch(r"−\d+(?:\.\d+)?", e):
            e = e[1:]
        elif re.search(r"\(−(\d+(?:\.\d+)?)\)$", e):
            e = re.sub(r"\(−(\d+(?:\.\d+)?)\)$", r"\1", e)
        elif re.search(r"(\d+(?:\.\d+)?)$", e):
            e = re.sub(r"(\d+(?:\.\d+)?)$", r"(−\1)", e)
        else:
            return
        self.just_evaluated = False
        self.expr = e
        self.refresh()

    def calcular(self):
        if self.just_evaluated or not self.expr:
            return
        try:
            resultado = evaluar(self.expr)
        except CalcError as error:
            self.sub_text = str(error)
            return
        app = MDApp.get_running_app()
        app.historial.insert(
            0,
            {
                "expr": self.bonito(self.expr),
                "result": resultado,
                "hora": datetime.now().strftime("%H:%M"),
            },
        )
        self.ultima_expr = self.bonito(self.expr)
        self.expr = resultado
        self.just_evaluated = True
        self.refresh()

    def cargar_valor(self, valor):
        self.expr = valor
        self.just_evaluated = False
        self.refresh()


    @staticmethod
    def bonito(expr):
        return re.sub(r"(?<=[\d\)%])([+−×÷^])", r" \1 ", expr)

    def refresh(self):
        if self.just_evaluated:
            self.main_text = self.expr
            self.sub_text = self.ultima_expr + " ="
        else:
            self.main_text = self.bonito(self.expr) if self.expr else "0"
            self.sub_text = self.vista_previa()
        n = len(self.main_text)
        if n <= 9:
            self.main_size = sp(54)
        elif n <= 13:
            self.main_size = sp(42)
        elif n <= 18:
            self.main_size = sp(32)
        else:
            self.main_size = sp(24)

    def vista_previa(self):
        if not self.expr:
            return ""
        try:
            valor = evaluar(self.expr)
        except CalcError:
            return ""
        if valor == self.expr:
            return ""
        return "= " + valor


class HistoryScreen(Screen):
    def on_kv_post(self, base_widget):
        self.ids.btn_volver.text = icono("arrow-left")
        self.ids.btn_borrar.text = icono("delete-outline")

    def on_pre_enter(self, *args):
        self.reconstruir()

    def reconstruir(self):
        app = MDApp.get_running_app()
        lista = self.ids.lista
        lista.clear_widgets()
        if not app.historial:
            vacio = Label(
                text="Aún no hay operaciones.\nLo que calcules aparecerá aquí.",
                halign="center",
                color=hexcolor(MUTED),
                font_size=sp(16),
                size_hint_y=None,
                height=sp(160),
            )
            lista.add_widget(vacio)
            return
        for item in app.historial:
            tarjeta = HistoryItem(expr=item["expr"], result=item["result"], hora=item["hora"])
            tarjeta.bind(on_release=lambda _t, r=item["result"]: app.usar_resultado(r))
            lista.add_widget(tarjeta)


class CalculadoraJTApp(MDApp):
    c_bg = ListProperty(hexcolor(BG))
    c_surface = ListProperty(hexcolor(SURFACE))
    c_text = ListProperty(hexcolor(TEXT))
    c_muted = ListProperty(hexcolor(MUTED))
    c_accent_soft = ListProperty(hexcolor(ACCENT_SOFT))

    def build(self):
        self.title = "calculadora jt"
        self.theme_cls.theme_style = "Dark"

        self.historial = []

        Builder.load_file(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui.kv"))

        self.sm = ScreenManager(transition=SlideTransition(duration=0.25))
        self.calc = CalcScreen(name="calc")
        self.hist = HistoryScreen(name="hist")
        self.sm.add_widget(self.calc)
        self.sm.add_widget(self.hist)
        Window.bind(on_keyboard=self._on_back)

        if platform in ("win", "linux", "macosx"):
            Window.size = (390, 780)
            Window.bind(on_textinput=self._on_textinput, on_key_down=self._on_key_down)
        return self.sm


    def _on_back(self, _window, key, *_args):
        # Botón "atrás" de Android (o Esc en PC): del historial vuelve a la calculadora
        if key == 27 and self.sm.current == "hist":
            self.volver_calculadora()
            return True
        return False

    def abrir_historial(self):
        self.sm.transition.direction = "left"
        self.sm.current = "hist"

    def volver_calculadora(self):
        self.sm.transition.direction = "right"
        self.sm.current = "calc"

    def usar_resultado(self, valor):
        self.calc.cargar_valor(valor)
        self.volver_calculadora()

    def borrar_historial(self):
        self.historial.clear()
        self.hist.reconstruir()


    def _on_textinput(self, _window, texto):
        if self.sm.current != "calc":
            return
        mapa = {"*": "×", "/": "÷", "-": "−", ",": ".", "=": "="}
        for caracter in texto:
            caracter = mapa.get(caracter, caracter)
            if caracter.isdigit() or caracter in "+−×÷^().%=":
                self.calc.press(caracter)

    def _on_key_down(self, _window, key, _scancode, _codepoint, _modifier):
        if self.sm.current != "calc":
            return
        if key in (13, 271):
            self.calc.press("=")
        elif key == 8:
            self.calc.press("⌫")
        elif key == 127:
            self.calc.press("C")


if __name__ == "__main__":
    CalculadoraJTApp().run()
