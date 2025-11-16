from kivy.app import App
from kivy.lang import Builder
from kivy.storage.jsonstore import JsonStore
import os 
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.button import Button
import requests
import kivy 
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from video_stream import OpenCVStream

import cv2
from kivy.clock import Clock
from kivy.graphics.texture import Texture
from threading import Thread
from functools import partial
from kivy.config import Config
Config.set('kivy','video','ffypyplayer')

BASE_URL = "http://127.0.0.1:8000"

class LoginScreen(Screen):
    pass
class SignupScreen(Screen):
    pass
class MainScreen (Screen):
    pass
class HomeScreen(Screen):
    pass
class CameraDiscoveryScreen(Screen):
    pass
class LiveStreamScreen(Screen):
    pass
class RecordsScreen(Screen):
    pass
class AlarmsScreen(Screen):
    pass
class SettingsScreen(Screen):
    pass
class MainApp(App):

    capture_thread = None
    stop_stream= False

    def build(self):

        self.store = JsonStore("user_data.json")
        root = Builder.load_file("ui/screens.kv")
        if self.load_token():
            print("token found")
            root.current = "main"
        else:
            print("no token found")
            root.current = "login"
        return root
    
    def login(self, username, password):
        try:
            response = requests.post(f"{BASE_URL}/auth/login", json={
                "username" : username,
                "password" : password,
            })
            data = response.json()
            if response.status_code==200:
                print("login Seccess:", data)
                self.token=data["access_token"]
                self.user_id= data["user_id"]
                self.store.put("auth",token=self.token,user_id=self.user_id)
                print("token saved")
                self.show_message("logged in successfully!")
                self.root.current = "main"
                self.on_enter_home()
            else:
                print("login failed", data["detail"])
                self.show_message("Username or Password is not correct")
        except Exception as e:
            print("error connecting to server:", e)
            
    def load_token(self):
        if self.store.exists("auth"):
            auth_data = self.store.get("auth")
            self.token = auth_data.get("token")
            self.user_id = auth_data.get("user_id")
            if self.token and self.user_id:
                return True
        return False
    
    def logout(self):
        if self.store.exists("auth"):
            self.store.delete("auth")
        self.token= None
        self.user_id = None
        self.root.current= "login"
        print("logged out")
        self.show_message("Logged out")

    def delete_account(self):
        try:
            Confirm= input("are you sure you want to delet your account?")
            if Confirm.lower() != "yes":
                print("Account deletion canceled")
                self.show_message("Account deletion canceled")
                return
            headers = {"Authorization":f"Bearer {self.token}"}
            response = requests.delete(f"{BASE_URL}/auth/delete_user/{self.user_id}",headers=headers) 
            if response.status_code==200:
                print("Account deleted")
                self.show_message("Account deleted")
                self.logout()
            else: 
                print("failed to delete account",response.json().get("detail"))
        except Exception as e:
            print("Error deleting account",e)


    def signup(self, username, password, email, phone):
        if username=='' or email=='':
            return self.show_message("Username or Email is not correct")
        if len(password) <= 8:
            return self.show_message("Passsword should be")
        else:
            try:
                response = requests.post(f"{BASE_URL}/auth/signup", json={ 
                    "username" : username,
                    "password" : password,
                    "email" : email,
                    "phone" : phone,
                })
                data = response.json()
                if response.status_code==200:
                    print("signup Seccess:", data)
                    self.root.current = "login"
                else:
                    print("signup failed", data["detail"])
            except Exception as e:
                print("error connecting to server:", e)       

    def on_enter_home(self):
        payload={"user_id":self.user_id}
        headers = {"Authorization":f"Bearer {self.token}"}
        try:
            response = requests.get(f"{BASE_URL}/camera/list",json=payload, headers=headers)
            if response.status_code==200:
                print("CAMERA LIST RESPONSE:", response.status_code, response.text)
                cameras= response.json()
                screen= self.root.get_screen("home")
                camera_list= screen.ids.camera_list
                camera_list.clear_widgets()
                for cam in cameras:
                    box = BoxLayout(size_hint_y=None, height="50dp")
                    del_btn = Button(text="Delete", size_hint_x=None, width="60dp")
                    btn = Button(text=f"{cam['cam_name']}({cam['cam_url']})",size_hint_y=None,height='50dp')
                    btn.bind(on_press=lambda x, c=cam: self.open_live_stream(c))
                    del_btn.bind(on_press=lambda x, c=cam: self.delete_camera(c))
                    box.add_widget(btn)
                    box.add_widget(del_btn)
                    camera_list.add_widget(box)
            else:
                print("error loading camera list", response.json())
                self.show_message("Error loading camera list")
        except Exception as e:
            print("error", e)

    def test_camera(self, cam_name,cam_url):
        respnse=requests.post(f"{BASE_URL}/camera/test",json={"cam_name":cam_name,"cam_url":cam_url},headers={"Authorization":f"Bearer{self.token}"})
        if respnse.status_code==200:
            print("camera accessible")
        else:
            print("camera not accessible", respnse.json()["detail"])

    def save_camera(self,cam_name, cam_url):
        if cam_name =='':
            return self.show_message("Camera's name is empty!")
        response = requests.post(f"{BASE_URL}/camera/add",json={"cam_name":cam_name,"cam_url":cam_url,"user_id":self.user_id},headers={"Authorization":f"Bearer{self.token}"})
        if response.status_code==200:
            print("camera saved successfully")
            self.root.current = "home"
            self.on_enter_home()
            self.show_message("Camera saved successfully")
        else:
            print("Erorr saving", response.json()["detail"])
            self.show_message("Erorr saving")

    def delete_camera(self,camera):
        cam_url = camera["cam_url"]
        try:
            
            headers = {"Authorization":f"Bearer {self.token}"}
            response = requests.delete(f"{BASE_URL}/camera/delete_camera/{cam_url}",headers=headers) 
            if response.status_code==200:
                print("Camera deleted")
                self.show_message("Camera deleted")
               
            else: 
                print("faild to delete camera",response.json().get("detail"))
                self.show_message("Faild to delete camera")
        except Exception as e:
            print("Error deleting camera",e)
            self.show_message("Error deleting camera")

    def start_live_stream(self, camera):
        self.stop_stream = False
        cam_url = camera["cam_url"]
        self.capture_thread = Thread(target=self.stream_video, args=(cam_url,),daemon=True)
        self.capture_thread.start()

    def stream_video(self,cam_url ):
        cap = cv2.VideoCapture(cam_url)
        if not cap.isOpened():
            print("cannot open the screen:",{cam_url})
            self.show_message("Cannot open the screen")
            return
        screen = self.root.get_screen("live_stream")
        while not self.stop_stream:
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            buf = frame.tobytes()
            #
            #for value in buf:
            #    print(value)
            #self.stop_stream = True
            #
            texture= Texture.create(size=(640,480), colorfmt='rgb') 
            texture.blit_buffer(buf, colorfmt='rgb', bufferfmt='ubyte')
            print(cv2.CAP_PROP_FRAME_WIDTH)
            print(frame.shape[1])
            #
            #texture= Texture.create(size=(frame.shape[1],frame.shape[0]), colorfmt='rgb') 
            #texture.blit_buffer(buf, colorfmt='rgb', bufferfmt='ubyte')

            Clock.schedule_once(partial(self.update_frame,screen,texture),0)
        cap.release()
        print("Stream ended")
    def update_frame(self, screen, texture, dt):
                if 'video_feed' in screen.ids:
                    screen.ids.video_feed.texture = texture
                    print("frame update in url")
                else: 
                    print("video_feed not found")

    
    def stop_live_stream(self):
        self.stop_stream = True

    def open_live_stream(self, camera):
        screen= self.root.get_screen('live_stream')
        screen.ids.cam_label.text= f"Live Stream - {camera['cam_name']}"
        screen.ids.status_label.text = "Streaming "
        self.root.current = "live_stream"
        self.start_live_stream(camera)
    
    def show_message(self, text):
        popup = Popup(title="Message", content=Label(text=text),
            size_hint=(0.3, 0.8))
        popup.open()

    def switch_screen(self, screen_name):
        try:
            main_screen = self.root.get_screen('main')
            screen_manager = main_screen.ids.main_screens
            screen_manager.current = screen_name 
        except Exception as e:
            print("Error switching screen", e)

    
if __name__=="__main__":
    MainApp().run()

#pip install fastapi uvicorn[standard]
#pip install kivy
#pip install sqlite3-binary
#pip install fastapi uvicorn sqlalchemy passlib[bcrypt] python-jose[cryptography]
#pip install bcrypt passlib
#pip install python-jose[cryptography] passlib[bcrypt]
#pip install uvicorn[standard]
#pip uninstall bcrypt passlib -y
#pip install bcrypt==4.0.1 passlib[bcrypt]==1.7.4

