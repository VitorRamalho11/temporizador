from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.carousel import Carousel
from kivy.uix.image import Image
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.metrics import sp
import math
import os
import time

# Tela principal com dois temporizadores
class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Layout principal
        layout = BoxLayout(orientation="vertical")

        # Layout para os temporizadores (lado a lado)
        layout_temporizadores = BoxLayout(orientation="horizontal", size_hint=(1, 0.8))
        
        # Temporizador da esquerda (30 segundos)
        self.label_esquerda = Label(
            text="30s", 
            font_size=Window.width * 0.18,  # Cabe em metade da tela
            size_hint=(0.5, 1),
            halign="center",
            valign="middle",
            color=(0, 1, 1, 1)  # Texto em ciano
        )
        self.label_esquerda.bind(on_touch_down=self.iniciar_temporizador_esquerda)
        layout_temporizadores.add_widget(self.label_esquerda)

        # Temporizador da direita (60 segundos)
        self.label_direita = Label(
            text="60s", 
            font_size=Window.width * 0.18,  # Cabe em metade da tela
            size_hint=(0.5, 1),
            halign="center",
            valign="middle",
            color=(0, 1, 1, 1)  # Texto em ciano
        )
        self.label_direita.bind(on_touch_down=self.iniciar_temporizador_direita)
        layout_temporizadores.add_widget(self.label_direita)

        layout.add_widget(layout_temporizadores)

        # Botão para ver instruções
        btn_instrucoes = Button(text="Instruções", font_size=sp(24), size_hint=(1, 0.2))
        btn_instrucoes.bind(on_press=self.ver_instrucoes)
        layout.add_widget(btn_instrucoes)

        self.add_widget(layout)

        # Inicializa os temporizadores
        self.tempo_esquerda = 30
        self.tempo_direita = 60
        self.temporizador_esquerda_ativo = False
        self.temporizador_direita_ativo = False

        # Carrega o som do alarme
        self.som_alarme = SoundLoader.load("alarme.wav")
        if not self.som_alarme:
            print("Erro: Arquivo 'alarme.wav' não encontrado!")

        # Define o fundo preto
        with self.canvas.before:
            Color(0, 0, 0, 1)  # Fundo preto
            self.rect = Rectangle(size=self.size, pos=self.pos)

        # Atualiza o tamanho do retângulo quando a tela for redimensionada
        self.bind(size=self.atualizar_retangulo, pos=self.atualizar_retangulo)

    def atualizar_retangulo(self, *args):
        """Atualiza o tamanho e a posição do retângulo do fundo."""
        self.rect.size = self.size
        self.rect.pos = self.pos

    def iniciar_temporizador_esquerda(self, instance, touch):
        """Inicia o temporizador da esquerda ao clicar no label."""
        if self.label_esquerda.collide_point(*touch.pos) and not self.temporizador_esquerda_ativo:
            self.tempo_esquerda = 30
            self.label_esquerda.text = "30s"
            self.fim_esquerda = time.monotonic() + 30
            Clock.schedule_interval(self.atualizar_temporizador_esquerda, 0.1)
            self.temporizador_esquerda_ativo = True

    def iniciar_temporizador_direita(self, instance, touch):
        """Inicia o temporizador da direita ao clicar no label."""
        if self.label_direita.collide_point(*touch.pos) and not self.temporizador_direita_ativo:
            self.tempo_direita = 60
            self.label_direita.text = "60s"
            self.fim_direita = time.monotonic() + 60
            Clock.schedule_interval(self.atualizar_temporizador_direita, 0.1)
            self.temporizador_direita_ativo = True

    def atualizar_temporizador_esquerda(self, dt):
        """Atualiza o temporizador da esquerda pelo relógio (não atrasa)."""
        self.tempo_esquerda = max(0, math.ceil(self.fim_esquerda - time.monotonic()))
        if self.tempo_esquerda > 0:
            self.label_esquerda.text = f"{self.tempo_esquerda}s"
        else:
            if self.som_alarme:
                self.som_alarme.play()
            self.label_esquerda.text = "30s"
            self.temporizador_esquerda_ativo = False
            return False  # para o agendamento

    def atualizar_temporizador_direita(self, dt):
        """Atualiza o temporizador da direita pelo relógio (não atrasa)."""
        self.tempo_direita = max(0, math.ceil(self.fim_direita - time.monotonic()))
        if self.tempo_direita > 0:
            self.label_direita.text = f"{self.tempo_direita}s"
        else:
            if self.som_alarme:
                self.som_alarme.play()
            self.label_direita.text = "60s"
            self.temporizador_direita_ativo = False
            return False  # para o agendamento

    def ver_instrucoes(self, instance):
        """Navega para a tela de instruções."""
        self.manager.current = "instrucoes"

# Tela de instruções com Carousel de imagens (rolagem vertical)
class InstructionScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical")

        # Carousel para as imagens (rolagem vertical)
        self.carousel = Carousel(direction="bottom", loop=True)
        for i in range(1, 21):  # 20 imagens (instrucao1.png até instrucao20.png)
            arquivo = f"instrucao{i}.png"
            if os.path.exists(arquivo):
                self.carousel.add_widget(Image(source=arquivo))

        layout.add_widget(self.carousel)

        # Botão para voltar à tela principal
        btn_voltar = Button(text="Voltar", font_size=sp(24), size_hint=(1, 0.2))
        btn_voltar.bind(on_press=self.voltar)
        layout.add_widget(btn_voltar)

        self.add_widget(layout)

    def voltar(self, instance):
        """Volta para a tela principal."""
        self.manager.current = "main"

# Gerenciador de telas
class TemporizadorApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MainScreen(name="main"))
        sm.add_widget(InstructionScreen(name="instrucoes"))
        return sm

# Executar o app
if __name__ == "__main__":
    TemporizadorApp().run()