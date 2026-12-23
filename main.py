import os

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.carousel import Carousel
from kivy.uix.image import AsyncImage
from kivy.uix.floatlayout import FloatLayout
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.metrics import sp

CIANO = (0, 1, 1, 1)
PRETO = (0, 0, 0, 1)


def botao(texto, tamanho, **kwargs):
    # background_normal vazio deixa o ciano puro, sem escurecer
    return Button(text=texto, font_size=sp(tamanho), bold=True, color=PRETO,
                  background_normal='', background_color=CIANO, **kwargs)


class Temporizador(Label):
    """Toque para iniciar; toque de novo para zerar."""

    def __init__(self, segundos, ao_terminar, **kwargs):
        super().__init__(text=f'{segundos}s', font_size=Window.width * 0.18,
                         color=CIANO, **kwargs)
        self.segundos = segundos
        self.restante = segundos
        self.evento = None
        self.ao_terminar = ao_terminar

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return False
        if self.evento:
            self.parar()
        else:
            self.evento = Clock.schedule_interval(self.atualizar, 1)
        return True

    def parar(self):
        if self.evento:
            self.evento.cancel()
        self.evento = None
        self.restante = self.segundos
        self.text = f'{self.segundos}s'

    def atualizar(self, dt):
        self.restante -= 1
        self.text = f'{self.restante}s'
        if self.restante <= 0:
            self.parar()
            self.ao_terminar()


class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.alarme = SoundLoader.load('alarme.wav')

        layout = BoxLayout(orientation='vertical')
        timers = BoxLayout(orientation='horizontal', size_hint=(1, 0.8))
        for segundos in (30, 60):
            timers.add_widget(Temporizador(segundos, self.tocar_alarme))
        layout.add_widget(timers)

        btn = botao('Instruções', 34, size_hint=(1, 0.2))
        btn.bind(on_press=self.ver_instrucoes)
        layout.add_widget(btn)
        self.add_widget(layout)

    def tocar_alarme(self):
        if self.alarme:
            self.alarme.play()

    def ver_instrucoes(self, instance):
        self.manager.current = 'instrucoes'


class InstructionScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = FloatLayout()

        self.carousel = Carousel(direction='bottom', loop=False,
                                 size_hint=(1, 0.68), pos_hint={'top': 0.97})
        self.imagens = {}
        for i in range(1, 40):
            arquivo = f'instrucao{i}.png'
            if os.path.exists(arquivo):
                img = AsyncImage(source=arquivo, fit_mode='contain', nocache=True)
                self.carousel.add_widget(img)
                self.imagens[i] = img
        layout.add_widget(self.carousel)

        atalhos = BoxLayout(size_hint=(1, 0.12), pos_hint={'x': 0, 'y': 0.15},
                            spacing=5, padding=[5, 0])
        for numero in (1, 9, 16, 23, 27, 34):
            btn = botao(str(numero), 24)
            btn.bind(on_press=lambda x, n=numero: self.ir_para(n))
            atalhos.add_widget(btn)
        layout.add_widget(atalhos)

        voltar = botao('Voltar', 34, size_hint=(1, 0.15), pos_hint={'x': 0, 'y': 0})
        voltar.bind(on_press=self.voltar)
        layout.add_widget(voltar)
        self.add_widget(layout)

    def ir_para(self, numero):
        if numero in self.imagens:
            self.carousel.load_slide(self.imagens[numero])

    def voltar(self, instance):
        self.manager.current = 'main'


class TemporizadorApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(InstructionScreen(name='instrucoes'))
        return sm


if __name__ == '__main__':
    TemporizadorApp().run()
