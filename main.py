import os
import sys
import mimetypes
import threading
import smtplib
from email.message import EmailMessage
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.utils import platform
from kivymd.app import MDApp
from kivymd.uix.filemanager import MDFileManager

GMAIL = "lamaralhadjmohand1@gmail.com"          # ton adresse Gmail
MOT_DE_PASSE_APP = "iyuy ybmz uftt tutm"    # mot de passe d'application ("    # mot de passe d'application (16 lettres)

KV = """
MDBoxLayout:
    orientation: "vertical"
    md_bg_color: app.theme_cls.bg_normal

    MDTopAppBar:
        id: barre
        title: "Envoi d'e-mail"
        left_action_items: [["email", lambda x: None]]
        right_action_items: [["paperclip", lambda x: app.ouvrir_fichiers()], ["theme-light-dark", lambda x: app.changer_theme()]]
        elevation: 2
    MDBoxLayout:
        orientation: "vertical"
        padding: "20dp"
        spacing: "14dp"
        md_bg_color: app.theme_cls.bg_normal
        #adaptive_height: True
 #     spacing: "10dp"
        
        MDTextField:
            id: dest
            hint_text: "Destinataire"
            icon_right:"email"
            mode: "rectangle"

        MDTextField:
            id: sujet
            hint_text: "Sujet"
            mode: "rectangle"

        MDTextField:
            id: message
            hint_text: "Message"
            icon_right:"pencil"
            mode: "rectangle"
            multiline: True
            max_height: "200dp"
        MDTextField:
            id: fichier
            icon_right:"folder"
            hint_text: "Fichier joint (facultatif)"
            mode: "rectangle"
       
   
    #MDFillRoundFlatIconButton:
        MDRectangleFlatIconButton:
            icon: "paperclip"
            icon_color:"white"
            text: "Joindre un fichier"
            text_color:"white"
            md_bg_color:"blue"
            size_hint:(1, 0.07)
            pos_hint: {"center_x": .5}
            on_release: app.ouvrir_fichiers()

   # MDFillRoundFlatIconButton:
        MDRectangleFlatIconButton:
            id: btn
            icon: "send"
            icon_color:"white"
            text: "Envoyer"
            text_color:"white"
            md_bg_color:"green"
            size_hint:(1, 0.07)
            pos_hint: {"center_x": .5}
            on_release: app.envoyer()
        MDRectangleFlatIconButton:
            id: btnn
            icon: "send"
            icon_color:"white"
            text: "Quitter"
            text_color:"white"
            md_bg_color:"red"
            size_hint:(1, 0.07)
            pos_hint: {"center_x": .5}
            on_release: app.quitter()
        

        MDLabel:
            id: statut
            text: ""
            halign: "center"
"""

class GmailApp(MDApp):
    fichier = None
    def changer_theme(self):
        if self.theme_cls.theme_style == "Light":
            self.theme_cls.theme_style = "Dark"
        else:
            self.theme_cls.theme_style = "Light"
    def build(self):
      
        self.gestionnaire = MDFileManager(
            exit_manager=self.fermer_fichiers,
            select_path=self.choisir_fichier,
        )
        return Builder.load_string(KV)
    def on_start(self):
        if platform == "android":
            try:
                from android.permissions import request_permissions, Permission
                request_permissions([
                    Permission.READ_EXTERNAL_STORAGE,
                    Permission.WRITE_EXTERNAL_STORAGE,
                ])
            except Exception:
                pass  

    
    def ouvrir_fichiers(self):
        if platform == "android":
            debut = "/storage/emulated/0"
        else:
            debut = os.path.expanduser("~")
        self.gestionnaire.show(debut)

    def choisir_fichier(self, chemin):
        self.root.ids.fichier.text = chemin
        self.fermer_fichiers()
        

    def fermer_fichiers(self, *args):
        self.gestionnaire.close()

    
    def envoyer(self):
        ids = self.root.ids
        dest = ids.dest.text.strip()
        sujet = ids.sujet.text.strip()
        message = ids.message.text.strip()
        fichier = ids.fichier.text.strip()

        if not dest or not sujet or not message:
            ids.statut.text = "Remplis tous les champs."
            return

        ids.btn.disabled = True
        ids.statut.text = "Envoi en cours..."
        threading.Thread(
            target=self._envoyer_thread,
            args=(dest, sujet, message, fichier),
            daemon=True,
        ).start()
        
    def envoyer(self):
        ids = self.root.ids
        dest = ids.dest.text.strip()
        sujet = ids.sujet.text.strip()
        message = ids.message.text.strip()

        if not dest or not sujet or not message:
            ids.statut.text = "Remplis tous les champs."
            return

        ids.btn.disabled = True
        ids.statut.text = "Envoi en cours..."
        threading.Thread(
            target=self._envoyer_thread,
            args=(dest, sujet, message, self.fichier),
            daemon=True,
        ).start()
        

    def _envoyer_thread(self, dest, sujet, message, fichier):
        try:
            msg = EmailMessage()
            msg["From"] = GMAIL
            msg["To"] = dest
            msg["Subject"] = sujet
            msg.set_content(message)
            if fichier:
                if not os.path.isfile(fichier):
                    raise FileNotFoundError(f"Fichier introuvable : {fichier}")
                mime, _ = mimetypes.guess_type(fichier)
                maintype, subtype = (mime or "application/octet-stream").split("/", 1)
                with open(fichier, "rb") as f:
                    msg.add_attachment(
                        f.read(),
                        maintype=maintype,
                        subtype=subtype,
                        filename=os.path.basename(fichier),
                    )

           
    
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as serveur:
                serveur.login(GMAIL, MOT_DE_PASSE_APP)
                serveur.send_message(msg)
            texte = "E-mail envoyé ✔"
        except smtplib.SMTPAuthenticationError:
            texte = "Erreur : adresse Gmail ou mot de passe d'application incorrect."
        except Exception as e:
            texte = f"Erreur : {e}"
        Clock.schedule_once(lambda dt: self._fin(texte))

    def _fin(self, texte):
        self.root.ids.statut.text = texte
        self.root.ids.btn.disabled = False
    def quitter(self):
        sys.exit()

GmailApp().run()
