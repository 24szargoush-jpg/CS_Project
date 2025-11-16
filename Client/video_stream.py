import cv2
from kivy.clock import Clock
from kivy.graphics.texture import Texture
from kivy.uix.image import Image

class OpenCVStream(Image):
    def __init__(self,stream_url, **kwargs):
        super(OpenCVStream, self).__init__(**kwargs)
        self.stream_url = stream_url
        self.capture = None
        self.frame_event = None

    def start(self):
        self.capture = cv2.VideoCapture(self.stream_url)
        if not self.capture.isOpened():
            print("Cannot open stream",self.stream_url)
            return
        self.frame_event = Clock.schedule_interval(self.updata_frame,1.0/30.0)#30 FPS

    def stop(self):
        if self.frame_event:
            self.frame_event.cancel()
            self.frame_event = None
        if self.capture:
            self.capture.release()
            self.capture= None

    def updata_frame(self,dt):
        if not self.capture:
            return
        ret, frame= self.capture.read()
        if ret:
            buf = cv2.flip(frame, 0).tobytes()
            texture = Texture.create(size=(frame.shape[1],frame.shape[0]), colorfmt='bgr')
            texture.blit_buffer(frame.tobytes(),colorfmt='bgr',bufferfmt='ubyte')
            self.texture = texture
        else:
            print("frame not received")
