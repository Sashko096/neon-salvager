# NEON SALVAGER — Android edition
# Touch controls: drag on the left half to move; hold FIRE to shoot; tap DASH to dash.
from kivy.config import Config
Config.set("graphics", "width", "900")
Config.set("graphics", "height", "600")
Config.set("graphics", "resizable", "1")

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Ellipse, Line
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.metrics import dp
from random import uniform, randint
from math import hypot, atan2, cos, sin

class Game(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.player = [0.5, 0.48]
        self.hp = 100
        self.score = 0
        self.wave = 1
        self.enemies = []
        self.bullets = []
        self.enemy_bullets = []
        self.particles = []
        self.move_vec = [0, 0]
        self.firing = False
        self.dash_cd = 0
        self.invuln = 0
        self.spawn_timer = 0
        self.game_over = False
        self.paused = False
        self.upgrade_pending = False
        self.fire_rate = 0.22
        self.fire_timer = 0
        self.damage = 25
        self.speed = 0.34
        self.touch_origin = None
        self.touch_pos = None
        self.hud = Label(text="", size_hint=(1, None), height=dp(42),
                         pos_hint={"top": 1}, color=(0.55, 1, 1, 1),
                         bold=True, font_size="16sp")
        self.add_widget(self.hud)
        self.fire_btn = Button(text="FIRE", size_hint=(None,None), size=(dp(94),dp(94)),
                               pos_hint={"right":.97,"y":.10}, background_normal="",
                               background_color=(0.05,.65,.85,.75), bold=True)
        self.fire_btn.bind(on_press=lambda *_: self.set_fire(True),
                           on_release=lambda *_: self.set_fire(False))
        self.add_widget(self.fire_btn)
        self.dash_btn = Button(text="DASH", size_hint=(None,None), size=(dp(76),dp(54)),
                               pos_hint={"right":.96,"y":.32}, background_normal="",
                               background_color=(.55,.18,.85,.8), bold=True)
        self.dash_btn.bind(on_press=lambda *_: self.dash())
        self.add_widget(self.dash_btn)
        self.pause_btn = Button(text="Ⅱ", size_hint=(None,None), size=(dp(48),dp(42)),
                                pos_hint={"right":.98,"top":.99}, background_normal="",
                                background_color=(.15,.2,.3,.8))
        self.pause_btn.bind(on_press=lambda *_: self.toggle_pause())
        self.add_widget(self.pause_btn)
        Clock.schedule_interval(self.update, 1/60)

    def set_fire(self, value):
        self.firing = value

    def toggle_pause(self):
        self.paused = not self.paused
        self.hud.text = "ПАУЗА" if self.paused else ""

    def dash(self):
        if self.dash_cd <= 0 and not self.game_over:
            dx,dy = self.move_vec
            if hypot(dx,dy) < .1:
                dx,dy = 1,0
            n = hypot(dx,dy)
            self.player[0] = min(.94,max(.06,self.player[0]+dx/n*.16))
            self.player[1] = min(.91,max(.09,self.player[1]+dy/n*.16))
            self.dash_cd = 2.0
            self.invuln = .35
            self.burst(self.player[0]*self.width,self.player[1]*self.height,18)

    def burst(self,x,y,count):
        for _ in range(count):
            a=uniform(0,6.283); sp=uniform(40,220)
            self.particles.append([x,y,cos(a)*sp,sin(a)*sp,uniform(.2,.6)])

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos) and touch.x < self.width*.52 and touch.y < self.height*.85:
            self.touch_origin = touch.pos
            self.touch_pos = touch.pos
            self._touch_uid = touch.uid
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if self.touch_origin and touch.uid == getattr(self,"_touch_uid",None):
            dx=(touch.x-self.touch_origin[0])/max(1,self.width*.13)
            dy=(touch.y-self.touch_origin[1])/max(1,self.height*.13)
            n=max(1,hypot(dx,dy))
            self.move_vec=[max(-1,min(1,dx/n)),max(-1,min(1,dy/n))]
            self.touch_pos=touch.pos
            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        if self.touch_origin and touch.uid == getattr(self,"_touch_uid",None):
            self.touch_origin=None; self.touch_pos=None; self.move_vec=[0,0]
            return True
        return super().on_touch_up(touch)

    def spawn_enemy(self):
        side=randint(0,3)
        if side==0: x,y=uniform(.05,.95),1.02
        elif side==1: x,y=uniform(.05,.95),-.02
        elif side==2: x,y=-.02,uniform(.05,.95)
        else: x,y=1.02,uniform(.05,.95)
        boss = self.wave%5==0 and not any(e[4] for e in self.enemies)
        self.enemies.append([x,y, 2 if boss else 1, 2 if boss else 1, boss, 0])

    def update(self, dt):
        if self.paused or self.game_over or self.width < 10 or self.height < 10:
            self.draw(); return
        dt=min(dt,.04)
        self.dash_cd=max(0,self.dash_cd-dt); self.invuln=max(0,self.invuln-dt)
        self.fire_timer-=dt
        px,py=self.player
        self.player[0]=min(.95,max(.05,px+self.move_vec[0]*self.speed*dt))
        self.player[1]=min(.92,max(.08,py+self.move_vec[1]*self.speed*dt))
        if self.firing and self.fire_timer<=0 and self.enemies:
            target=min(self.enemies,key=lambda e:hypot(e[0]-self.player[0],e[1]-self.player[1]))
            a=atan2(target[1]-self.player[1],target[0]-self.player[0])
            self.bullets.append([self.player[0],self.player[1],cos(a)*.95,sin(a)*.95])
            self.fire_timer=self.fire_rate
        self.spawn_timer-=dt
        if self.spawn_timer<=0:
            self.spawn_enemy()
            self.spawn_timer=max(.38,1.25-self.wave*.045)
        for e in self.enemies[:]:
            dx=self.player[0]-e[0]; dy=self.player[1]-e[1]; n=max(.001,hypot(dx,dy))
            e[0]+=dx/n*dt*(.12 if e[4] else .19+self.wave*.006)
            e[1]+=dy/n*dt*(.12 if e[4] else .19+self.wave*.006)
            if n<.045 and self.invuln<=0:
                self.hp-=18 if e[4] else 9
                self.invuln=.5
            e[5]+=dt
        for b in self.bullets[:]:
            b[0]+=b[2]*dt; b[1]+=b[3]*dt
            if not(0<=b[0]<=1 and 0<=b[1]<=1):
                self.bullets.remove(b); continue
            for e in self.enemies[:]:
                if hypot(b[0]-e[0],b[1]-e[1])<(.065 if e[4] else .035):
                    e[2]-=self.damage/25
                    if b in self.bullets:self.bullets.remove(b)
                    if e[2]<=0:
                        self.score+=100 if e[4] else 10
                        self.burst(e[0]*self.width,e[1]*self.height,16 if e[4] else 7)
                        self.enemies.remove(e)
                    break
        for p in self.particles[:]:
            p[0]+=p[2]*dt; p[1]+=p[3]*dt; p[4]-=dt
            if p[4]<=0:self.particles.remove(p)
        if self.hp<=0:
            self.hp=0; self.game_over=True
        if self.score>=self.wave*180:
            self.wave+=1
            self.hp=min(100,self.hp+12)
            self.upgrade_pending=True
            self.paused=True
            self.show_upgrade()
        self.draw()

    def show_upgrade(self):
        self.hud.text=f"WAVE {self.wave-1} CLEAR!  ВИБЕРИ ПОКРАЩЕННЯ"
        self.upgrade_box=FloatLayout(size_hint=(None,None),size=(dp(280),dp(190)),
                                     pos_hint={"center_x":.5,"center_y":.52})
        choices=[("⚡ Швидша стрільба",self.up_fire),("✦ Більше шкоди",self.up_damage),("♥ Ремонт +35 HP",self.up_heal)]
        for i,(label,fn) in enumerate(choices):
            b=Button(text=label,size_hint=(1,None),height=dp(52),pos_hint={"x":0,"top":1-i*.34},
                     background_normal="",background_color=(.08,.32,.48,.96))
            b.bind(on_press=lambda _,f=fn:self.choose_upgrade(f))
            self.upgrade_box.add_widget(b)
        self.add_widget(self.upgrade_box)

    def choose_upgrade(self,fn):
        fn(); self.remove_widget(self.upgrade_box); self.paused=False; self.hud.text=""
    def up_fire(self): self.fire_rate=max(.08,self.fire_rate*.82)
    def up_damage(self): self.damage+=12
    def up_heal(self): self.hp=min(100,self.hp+35)

    def draw(self):
        self.canvas.clear()
        w,h=self.width,self.height
        with self.canvas:
            Color(.015,.025,.07,1); Rectangle(pos=self.pos,size=self.size)
            # Neon grid
            Color(.05,.18,.25,.45)
            for x in range(0,int(w),int(max(25,dp(42)))): Line(points=[x,0,x,h],width=1)
            for y in range(0,int(h),int(max(25,dp(42)))): Line(points=[0,y,w,y],width=1)
            # stars
            Color(.15,.5,.65,.6)
            for i in range(28):
                x=(i*173+int(self.score*1.3))%max(1,int(w)); y=(i*97)%max(1,int(h))
                Ellipse(pos=(x,y),size=(dp(2),dp(2)))
            for b in self.bullets:
                Color(.2,1,1,1); Ellipse(pos=(b[0]*w-dp(4),b[1]*h-dp(4)),size=(dp(8),dp(8)))
            for e in self.enemies:
                if e[4]:
                    Color(1,.15,.45,1); Ellipse(pos=(e[0]*w-dp(24),e[1]*h-dp(24)),size=(dp(48),dp(48)))
                    Color(1,.7,.85,1); Line(circle=(e[0]*w,e[1]*h,dp(28)),width=2)
                else:
                    Color(1,.28,.22,1); Ellipse(pos=(e[0]*w-dp(13),e[1]*h-dp(13)),size=(dp(26),dp(26)))
            for p in self.particles:
                Color(.2,.9,1,max(0,p[4]*2)); Ellipse(pos=(p[0]-dp(3),p[1]-dp(3)),size=(dp(6),dp(6)))
            px,py=self.player
            Color(.1,.9,1,1); Ellipse(pos=(px*w-dp(15),py*h-dp(15)),size=(dp(30),dp(30)))
            Color(.8,1,1,1); Line(circle=(px*w,py*h,dp(21)),width=1.5)
            if self.touch_origin:
                Color(.2,.8,1,.35); Line(circle=(self.touch_origin[0],self.touch_origin[1],dp(42)),width=2)
                Color(.3,1,1,.5); Ellipse(pos=(self.touch_pos[0]-dp(12),self.touch_pos[1]-dp(12)),size=(dp(24),dp(24)))
            # HP bar
            Color(.08,.12,.2,1); Rectangle(pos=(dp(12),h-dp(65)),size=(dp(170),dp(12)))
            Color(.15,1,.55,1); Rectangle(pos=(dp(12),h-dp(65)),size=(dp(170)*self.hp/100,dp(12)))
        self.hud.text=f"HP {self.hp}     SCORE {self.score}     WAVE {self.wave}     DASH {'READY' if self.dash_cd<=0 else str(round(self.dash_cd,1))}"

class StartScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        from kivy.uix.boxlayout import BoxLayout
        box=BoxLayout(orientation="vertical",padding=dp(28),spacing=dp(18))
        box.add_widget(Label(text="[b]NEON SALVAGER[/b]",markup=True,font_size="34sp",color=(.2,.95,1,1)))
        box.add_widget(Label(text="Захисти сектор. Переживи хвилі ворогів.\n\nЛІВА ЧАСТИНА: торкайся й тягни для руху\nFIRE: утримуй для стрільби\nDASH: ривок\nКожні 5 хвиль — бос!",halign="center",font_size="18sp"))
        b=Button(text="ПОЧАТИ ГРУ",size_hint=(1,None),height=dp(64),background_normal="",background_color=(.05,.55,.75,1),font_size="22sp")
        b.bind(on_press=lambda *_:setattr(self.manager,"current","game"))
        box.add_widget(b); self.add_widget(box)

class GameScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.game=Game()
        self.add_widget(self.game)

class NeonApp(App):
    def build(self):
        Window.clearcolor=(.01,.02,.06,1)
        sm=ScreenManager()
        sm.add_widget(StartScreen(name="start"))
        sm.add_widget(GameScreen(name="game"))
        return sm

if __name__=="__main__":
    NeonApp().run()
