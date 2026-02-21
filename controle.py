import pygame
import random
import os
from constantes import *

# Variables globales
img_vaisseau = None
img_vaisseau_solide = None
img_vaisseau_puissant = None
img_meteorite = None
img_meteorite_rouge = None

def init_images():
    """Charge les images et gère la transparence"""
    global img_vaisseau, img_vaisseau_solide, img_vaisseau_puissant, img_meteorite, img_meteorite_rouge
    try:
        # --- VAISSEAUX ---
        if os.path.exists("vaisseau.png"):
            raw = pygame.image.load("vaisseau.png").convert()
            raw.set_colorkey(BLANC)
            img_vaisseau = pygame.transform.scale(raw, (80, 80))
        
        if os.path.exists("vaisseausolide.png"):
            img_vaisseau_solide = pygame.transform.scale(pygame.image.load("vaisseausolide.png").convert_alpha(), (80, 80))
        elif os.path.exists("vaisseausolide.png"):
            raw = pygame.image.load("vaisseausolide.png").convert(); raw.set_colorkey((0,0,0)) 
            img_vaisseau_solide = pygame.transform.scale(raw, (80, 80))
            
        if os.path.exists("vaisseaupuissant.png"):
            raw_p = pygame.image.load("vaisseaupuissant.png").convert(); raw_p.set_colorkey(BLANC) 
            img_vaisseau_puissant = pygame.transform.scale(raw_p, (80, 80))
            
        # --- METEORITES ---
        # Normale
        if os.path.exists("meteore.png"):
            raw_met = pygame.image.load("meteore.png")
            if raw_met.get_alpha() is None: raw_met = raw_met.convert(); raw_met.set_colorkey(BLANC)
            else: raw_met = raw_met.convert_alpha()
            img_meteorite = pygame.transform.scale(raw_met, (50, 50))
            
        # Rouge
        if os.path.exists("meteore_rouge.png"):
            img_meteorite_rouge = pygame.transform.scale(pygame.image.load("meteore_rouge.png").convert_alpha(), (60, 60))
        else:
            img_meteorite_rouge = pygame.Surface((60,60)); img_meteorite_rouge.fill(ROUGE)

    except Exception as e:
        print(f"Erreur chargement images : {e}")

class Joueur(pygame.sprite.Sprite):
    def __init__(self, type_vaisseau=0):
        super().__init__()
        self.type = type_vaisseau
        
        # Sélection de l'image selon le vaisseau choisi
        vaisseaux_imgs = [img_vaisseau, img_vaisseau_solide, img_vaisseau_puissant]
        if vaisseaux_imgs[type_vaisseau]: self.image = vaisseaux_imgs[type_vaisseau]
        else: self.image = pygame.Surface((80, 60)); self.image.fill(BLEU_FUTUR)
        
        # Création du masque pour des collisions précises
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect(centerx=LARGEUR//2, bottom=HAUTEUR-10)
        self.surchauffe = 0; self.est_surchauffe = False
        self.debut_blocage = 0; self.dernier_tir = 0; self.message_rp_timer = 0 

        # Statistiques des vaisseaux
        if type_vaisseau == 1: # AEGIS
            self.hp = 2; self.cout_tir = 25; self.delai_tir = 400; self.vitesse = 4
        elif type_vaisseau == 2: # HYPERION
            self.hp = 1; self.cout_tir = 10; self.delai_tir = 120; self.vitesse = 8
        else: # NEBULA
            self.hp = 1; self.cout_tir = 25; self.delai_tir = 400; self.vitesse = 8

    def update(self):
        maintenant = pygame.time.get_ticks()
        touches = pygame.key.get_pressed()

        # Déplacements
        if touches[pygame.K_LEFT]: self.rect.x -= self.vitesse
        if touches[pygame.K_RIGHT]: self.rect.x += self.vitesse
        if touches[pygame.K_UP]: self.rect.y -= self.vitesse
        if touches[pygame.K_DOWN]: self.rect.y += self.vitesse

        # Empêche de sortir de l'écran
        self.rect.clamp_ip(pygame.Rect(0, 0, LARGEUR, HAUTEUR))

        # Gestion du système de surchauffe
        if self.est_surchauffe:
            # Récupération après 5 secondes de blocage
            if maintenant - self.debut_blocage > 5000: self.est_surchauffe = False; self.surchauffe = 0
        elif self.surchauffe > 0: 
            # Refroidissement progressif
            self.surchauffe -= 0.5 

    def tirer(self, all_sprites, balles):
        if self.est_surchauffe: return
        maintenant = pygame.time.get_ticks()
        if maintenant - self.dernier_tir > self.delai_tir:
            self.surchauffe += self.cout_tir
            self.dernier_tir = maintenant

            # Création de la balle au centre du vaisseau
            balle = Balle(self.rect.centerx, self.rect.top)
            all_sprites.add(balle); balles.add(balle)

            # Vérification de la surchauffe après le tir
            if self.surchauffe >= 100: 
                self.est_surchauffe = True; 
                self.debut_blocage = maintenant

class Ennemi(pygame.sprite.Sprite):
    def __init__(self, score_actuel=0):
        super().__init__()
        
        # Calcul du niveau +1 niveau tous les 100 points
        niveau = score_actuel // 100 + 1
        
        # Météorite rouge apparaît seulement au niveau 2 ou plus
        is_rouge = False
        if niveau >= 2 and random.random() < 0.12:
            is_rouge = True

        if is_rouge:
            self.type = "rouge"
            if img_meteorite_rouge:
                self.image = img_meteorite_rouge
                self.mask = pygame.mask.from_surface(self.image)
            else:
                self.image = pygame.Surface((60,60)); self.image.fill(ROUGE)
                self.mask = pygame.mask.from_surface(self.image)
            # Les rouges vont plus vite
            bonus_speed_type = 2 
        else:
            self.type = "normal"
            taille = random.randrange(30, 60)
            if img_meteorite:
                self.image = pygame.transform.scale(img_meteorite, (taille, taille))
                self.mask = pygame.mask.from_surface(self.image)
            else:
                self.image = pygame.Surface((taille, taille)); self.image.fill(GRIS)
                self.mask = pygame.mask.from_surface(self.image)
            bonus_speed_type = 0

        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(LARGEUR - self.rect.width)
        # Les météorites apparaissent au-dessus de l'écran
        self.rect.y = random.randrange(-100, -40)
        
        # La vitesse des météorites augmente avec le score
        vitesse_base = random.randrange(2, 6)
        bonus_score = score_actuel // 40 
        if bonus_score > 10: bonus_score = 10
        
        self.speedy = vitesse_base + bonus_score + bonus_speed_type
        # Légère dérive latérale des météorites
        self.speedx = random.randrange(-1, 2)

    def update(self):
        self.rect.y += self.speedy
        self.rect.x += self.speedx
        # Supprime la météorite si elle sort de l'écran
        if self.rect.top > HAUTEUR + 10 or self.rect.left < -100 or self.rect.right > LARGEUR + 100:
            self.kill()

class Balle(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((5, 15)); self.image.fill((255, 255, 0))
        self.rect = self.image.get_rect()
        self.rect.bottom = y; self.rect.centerx = x
        self.speedy = -12 # Vitesse de la balle vers le haut
    def update(self):
        self.rect.y += self.speedy
        if self.rect.bottom < 0: self.kill() # Supprime la balle si elle sort de l'écran

class Etoile(pygame.sprite.Sprite):
    """Décor d'étoiles en mouvement pour l'arrière-plan"""
    def __init__(self):
        super().__init__()
        self.taille = random.randint(1, 3)
        self.image = pygame.Surface((self.taille, self.taille)); self.image.fill(BLANC)
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(LARGEUR); self.rect.y = random.randrange(HAUTEUR)
        self.vitesse = random.randrange(1, 4)
    def update(self):
        self.rect.y += self.vitesse
        if self.rect.top > HAUTEUR: self.rect.y = random.randrange(-20, -5); self.rect.x = random.randrange(LARGEUR)