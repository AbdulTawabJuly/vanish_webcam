"""Ask for Goku's shared teleport hold time after the webcam selection."""
from __future__ import annotations

import math
import cv2
import numpy as np

try:
    from . import theme
except ImportError:
    import theme


def parse_goku_delay(text: str) -> float:
    value = float(text.strip().replace(',', '.') or '1')
    if not math.isfinite(value) or value <= 0:
        raise ValueError('Enter a number greater than zero.')
    return value


def choose_goku_delay() -> float | None:
    title = 'Goku - Gesture hold time'
    text, selected, error = '1', True, ''
    action = [None]

    def on_mouse(event, x, y, flags, userdata):
        if event == cv2.EVENT_LBUTTONUP and 310 <= y <= 370:
            if 395 <= x <= 670:
                action[0] = 'confirm'
            elif 50 <= x <= 310:
                action[0] = 'cancel'

    cv2.namedWindow(title, cv2.WINDOW_AUTOSIZE)
    cv2.setMouseCallback(title, on_mouse)
    try:
        while True:
            window = np.full((410,720,3),theme.BACKGROUND,np.uint8)
            def label(message, position, size=.56, color=theme.TEXT, thickness=1):
                cv2.putText(window,message,position,cv2.FONT_HERSHEY_SIMPLEX,size,color,thickness,cv2.LINE_AA)
            label('GOKU - GESTURE HOLD TIME',(50,56),.78,thickness=2)
            cv2.rectangle(window,(50,68),(107,71),theme.ACCENT,-1)
            label('How long to hold the gesture to vanish or reappear?',(50,103),.53,theme.MUTED)
            cv2.rectangle(window,(50,130),(670,200),theme.SURFACE,-1)
            cv2.rectangle(window,(50,130),(670,200),theme.ACCENT if selected else theme.OUTLINE,2)
            label(text or '1 (default)',(70,177),.9)
            label('seconds',(540,175),.6,theme.MUTED)
            label('Examples: 0.1, 0.5, 1, 2  |  Enter to confirm',(50,233),.53,theme.MUTED)
            label('The same time applies to vanishing and reappearing.',(50,258),.51,theme.FAINT)
            if error:
                label(error,(50,289),.50,theme.ERROR)
            for x1,x2,caption in ((50,310,'Cancel'),(395,670,'Continue')):
                primary = caption == 'Continue'
                cv2.rectangle(window,(x1,310),(x2,370),theme.ACCENT if primary else theme.SURFACE,-1)
                if not primary:
                    cv2.rectangle(window,(x1,310),(x2,370),theme.OUTLINE,2)
                width = cv2.getTextSize(caption,cv2.FONT_HERSHEY_SIMPLEX,.65,1)[0][0]
                label(caption,((x1+x2)//2-width//2,348),.65,theme.BACKGROUND if primary else theme.TEXT)
            cv2.imshow(title,window)
            key = cv2.waitKey(30) & 0xFF
            if key == 27 or action[0] == 'cancel' or cv2.getWindowProperty(title,cv2.WND_PROP_VISIBLE) < 1:
                return None
            if key in (10,13) or action[0] == 'confirm':
                action[0] = None
                try:
                    return parse_goku_delay(text)
                except ValueError:
                    error = 'Enter a number greater than zero (e.g. 0.5).'
                    selected = True
            elif key in (8,127):
                text = '' if selected else text[:-1]
                selected, error = False, ''
            elif key == 1:
                selected = True
            elif key in b'0123456789.,-':
                if selected:
                    text = ''
                if len(text) < 18:
                    text += chr(key)
                selected, error = False, ''
    finally:
        cv2.destroyWindow(title)
