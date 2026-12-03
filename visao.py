"""Funções auxiliares de captura e localização de elementos na tela."""
import threading
import time

import cv2
import mss
import numpy as np


def capturar(monitor_idx=1):
    """Captura o monitor e retorna (imagem BGR, dados do monitor, fator de escala)."""
    with mss.mss() as sct:
        monitor = sct.monitors[monitor_idx]
        captura = sct.grab(monitor)
        imagem = cv2.cvtColor(np.array(captura), cv2.COLOR_BGRA2BGR)
        fator = imagem.shape[1] / monitor["width"]
        return imagem, monitor, fator


def _centro(monitor, fator, canto, largura, altura):
    """Calcula o centro do alvo encontrado em coordenadas do mouse."""
    x = monitor["left"] + (canto[0] + largura / 2) / fator
    y = monitor["top"] + (canto[1] + altura / 2) / fator
    return int(x), int(y)


# Posição por indicação (tecla F8)
def posicao_por_indicacao(tecla="<f8>", parar=None):
    """Aguarda o usuário posicionar o mouse e apertar a tecla escolhida."""
    from pynput import keyboard
    from pynput.mouse import Controller

    mouse = Controller()
    pronto = threading.Event()
    escolhida = {}

    def marcar():
        escolhida["xy"] = mouse.position
        pronto.set()

    with keyboard.GlobalHotKeys({tecla: marcar}):
        while not pronto.wait(0.2):
            if parar is not None and parar.is_set():
                return None
    return escolhida["xy"]


# Template matching em escala única
def localizar(referencia, limiar=0.85, monitor_idx=1):
    """Procura a imagem de referência na tela e retorna (x, y, similaridade) ou None."""
    ref = cv2.imread(referencia)
    if ref is None:
        raise FileNotFoundError(f"Não foi possível abrir a referência: {referencia}")
    tela, monitor, fator = capturar(monitor_idx)
    res = cv2.matchTemplate(tela, ref, cv2.TM_CCOEFF_NORMED)
    _, sim, _, canto = cv2.minMaxLoc(res)
    if sim < limiar:
        return None
    altura, largura = ref.shape[:2]
    x, y = _centro(monitor, fator, canto, largura, altura)
    return x, y, float(sim)


# Busca repetida com tempo limite (timeout)
def esperar_e_localizar(referencia, limiar=0.85, timeout=10, intervalo=0.5,
                        parar=None, funcao=localizar):
    """Tenta localizar o alvo até encontrar, atingir o timeout ou ser cancelado."""
    inicio = time.monotonic()
    while time.monotonic() - inicio < timeout:
        if parar is not None and parar.is_set():
            return None
        achou = funcao(referencia, limiar)
        if achou is not None:
            return achou
        time.sleep(intervalo)
    return None


# Template matching testando várias escalas
def localizar_multiescala(referencia, limiar=0.80, monitor_idx=1,
                          escalas=(0.8, 1.0, 1.2, 1.4)):
    """Procura a referência redimensionando em diferentes escalas."""
    ref = cv2.imread(referencia)
    if ref is None:
        raise FileNotFoundError(f"Não foi possível abrir a referência: {referencia}")
    tela, monitor, fator = capturar(monitor_idx)
    melhor = None
    for escala in escalas:
        r = cv2.resize(ref, None, fx=escala, fy=escala)
        altura, largura = r.shape[:2]
        if altura < 8 or largura < 8:
            continue
        if altura > tela.shape[0] or largura > tela.shape[1]:
            continue
        res = cv2.matchTemplate(tela, r, cv2.TM_CCOEFF_NORMED)
        _, sim, _, canto = cv2.minMaxLoc(res)
        if melhor is None or sim > melhor[0]:
            melhor = (sim, canto, largura, altura)
    if melhor is None or melhor[0] < limiar:
        return None
    sim, canto, largura, altura = melhor
    x, y = _centro(monitor, fator, canto, largura, altura)
    return x, y, float(sim)


# Detecção de alvo pela cor em HSV
def localizar_por_cor(hsv_min, hsv_max, area_minima=500, monitor_idx=1):
    """Encontra a maior região na tela dentro da faixa de cor HSV informada."""
    tela, monitor, fator = capturar(monitor_idx)
    hsv = cv2.cvtColor(tela, cv2.COLOR_BGR2HSV)
    mascara = cv2.inRange(hsv, np.array(hsv_min), np.array(hsv_max))
    contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contornos:
        return None
    maior = max(contornos, key=cv2.contourArea)
    area = cv2.contourArea(maior)
    if area < area_minima:
        return None
    x, y, largura, altura = cv2.boundingRect(maior)
    cx, cy = _centro(monitor, fator, (x, y), largura, altura)
    return cx, cy, float(area)
