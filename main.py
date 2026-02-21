import pygame, os, random
from constantes import *
import controle 
from controle import Joueur, Ennemi, Etoile, Balle, init_images

# Initialisation Pygame
pygame.init()
ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Space Shooter - Chef d'œuvre")
init_images()
clock = pygame.time.Clock()

# Polices d'écriture
font = pygame.font.SysFont("arial", 25)
font_small = pygame.font.SysFont("arial", 20)
font_menu = pygame.font.SysFont("arial", 35, bold=True)
font_titre = pygame.font.SysFont("arial", 60, bold=True)
font_alerte = pygame.font.SysFont("arial", 22, bold=True)

# Sauvegarde et chargement des données
def charger_data():
    v_id = 0; possedes = [True, False, False]
    if os.path.exists("save.txt"):
        with open("save.txt", "r") as f:
            lines = f.readlines()
            try:
                v_id = int(lines[0].strip())
                possedes = [l.strip() == "True" for l in lines[1:4]]
            except: pass
    return v_id, possedes

def sauvegarder_data(v_id, possedes):
    with open("save.txt", "w") as f:
        f.write(f"{v_id}\n")
        for p in possedes: f.write(f"{p}\n")

def charger_or():
    if os.path.exists("or.txt"):
        with open("or.txt", "r") as f:
            try: return int(f.read())
            except: return 0
    return 0

def sauvegarder_or(m):
    with open("or.txt", "w") as f: f.write(str(m))

def charger_record():
    if os.path.exists("record.txt"):
        with open("record.txt", "r") as f:
            try: return int(f.read())
            except: return 0
    return 0

def sauvegarder_record(r):
    with open("record.txt", "w") as f: f.write(str(r))

# Fonction de réinitialisation complète du jeu
def reinitialiser_sauvegarde():
    global or_total, record, vaisseau_actif, possedes
    or_total = 0
    record = 0
    vaisseau_actif = 0 
    possedes = [True, False, False] 
    
    sauvegarder_or(0)
    sauvegarder_record(0)
    sauvegarder_data(0, possedes)
    print("Jeu réinitialisé !")

# --- UI INTERFACE UTILISATEUR ---
def dessiner_encadre_ui(surface, texte, x, y, font_use, col=BLANC, anchor="topleft"):
    txt_surf = font_use.render(texte, True, col)
    rect = txt_surf.get_rect()
    rect.width += 20; rect.height += 10
    if anchor == "topleft": rect.topleft = (x, y)
    elif anchor == "topright": rect.topright = (x, y)
    elif anchor == "center": rect.center = (x, y)
    pygame.draw.rect(surface, GRIS, rect, border_radius=12)
    pygame.draw.rect(surface, BLANC, rect, 2, border_radius=12)
    surface.blit(txt_surf, txt_surf.get_rect(center=rect.center))

def dessiner_barre_surchauffe(surface, x, y, niveau, bloque):
    fill = (niveau / 100) * 150
    couleur = VERT
    if niveau > 40: couleur = JAUNE_OR
    if niveau > 75: couleur = ORANGE
    if bloque: couleur = ROUGE
    pygame.draw.rect(surface, GRIS, (x, y, 150, 22), border_radius=5)
    pygame.draw.rect(surface, couleur, (x, y, fill, 22), border_radius=5)
    pygame.draw.rect(surface, BLANC, (x, y, 150, 22), 2, border_radius=5)
    txt = "SURCHAUFFE !" if bloque else "CHALEUR"
    surface.blit(font_small.render(txt, True, ROUGE if bloque else BLANC), (x, y-25))

def dessiner_ui_jeu(surface, joueur, score, record, gold):
    dessiner_encadre_ui(surface, f"Score: {score}", 20, 20, font)
    dessiner_encadre_ui(surface, f"Record: {record}", 20, 70, font_small, JAUNE_OR)
    dessiner_encadre_ui(surface, f"Niveau: {score // 100 + 1}", 20, 110, font_small, GRIS_CLAIR)
    dessiner_encadre_ui(surface, f"{gold} Gold", LARGEUR - 200, 20, font, JAUNE_OR, anchor="topright")
    dessiner_barre_surchauffe(surface, LARGEUR - 170, 45, joueur.surchauffe, joueur.est_surchauffe)

def dessiner_bouton(surface, text, x, y, w, h, col_base, col_hover):
    m_pos = pygame.mouse.get_pos(); m_click = pygame.mouse.get_pressed()
    rect = pygame.Rect(x, y, w, h)
    col = col_hover if rect.collidepoint(m_pos) else col_base
    pygame.draw.rect(surface, col, rect, border_radius=15)
    pygame.draw.rect(surface, BLANC, rect, 3, border_radius=15)
    txt_surf = font_menu.render(text, True, NOIR)
    txt_rect = txt_surf.get_rect(center=rect.center)
    surface.blit(txt_surf, txt_rect)
    return rect.collidepoint(m_pos) and m_click[0] == 1

def dessiner_cadenas(surface, x, y):
    s = pygame.Surface((80, 80)); s.set_alpha(180); s.fill(NOIR); surface.blit(s, (x, y))
    cx, cy = x + 40, y + 40
    rect_anse = pygame.Rect(cx - 12, cy - 25, 24, 25)
    pygame.draw.arc(surface, GRIS_CLAIR, rect_anse, 0, 3.14, 4)
    pygame.draw.line(surface, GRIS_CLAIR, (cx - 12, cy - 13), (cx - 12, cy - 5), 4)
    pygame.draw.line(surface, GRIS_CLAIR, (cx + 12, cy - 13), (cx + 12, cy - 5), 4)
    pygame.draw.rect(surface, JAUNE_OR, (cx - 18, cy - 5, 36, 28), border_radius=5)
    pygame.draw.rect(surface, BLANC, (cx - 18, cy - 5, 36, 28), 2, border_radius=5)
    pygame.draw.circle(surface, NOIR, (cx, cy + 7), 4)
    pygame.draw.line(surface, NOIR, (cx, cy + 7), (cx, cy + 15), 3)

# Initialisation des groupes de sprites
all_sprites = pygame.sprite.Group(); ennemis = pygame.sprite.Group()
balles = pygame.sprite.Group(); etoiles = pygame.sprite.Group()
for i in range(50): etoiles.add(Etoile())

vaisseau_actif, possedes = charger_data()
or_total = charger_or(); record = charger_record()
running = True; EN_MENU, EN_BOUTIQUE, EN_JEU, EN_PAUSE = True, False, False, False
game_over = False; joueur = None

def reset_game():
    global joueur, score, game_over
    score = 0; game_over = False; all_sprites.empty(); ennemis.empty(); balles.empty()
    for i in range(50): all_sprites.add(Etoile())
    joueur = Joueur(vaisseau_actif); all_sprites.add(joueur)
    for i in range(8): ennemis.add(Ennemi(0)); all_sprites.add(ennemis.sprites()[-1])

# Boucle principale du jeu
while running:
    clock.tick(FPS)

    # Gestion des événements
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False
        if event.type == pygame.KEYDOWN and EN_JEU:
            if event.key == pygame.K_ESCAPE and not game_over: EN_PAUSE = not EN_PAUSE
            if event.key == pygame.K_SPACE and not game_over and not EN_PAUSE: joueur.tirer(all_sprites, balles)
            if event.key == pygame.K_r and game_over: reset_game()
            if event.key == pygame.K_q and game_over: EN_JEU, EN_MENU = False, True

    # Écran menu accueil
    if EN_MENU:
        ecran.fill(NOIR); etoiles.update(); etoiles.draw(ecran)
        
        # Bouton reset
        if dessiner_bouton(ecran, "RESET", 20, 20, 160, 50, ROUGE, ORANGE):
            reinitialiser_sauvegarde()

        dessiner_encadre_ui(ecran, f"Or: {or_total}", LARGEUR - 180, 20, font_menu, JAUNE_OR)
        titre = font_titre.render("SPACE SHOOTER", True, BLEU_FUTUR)
        ecran.blit(titre, titre.get_rect(center=(LARGEUR//2, 150)))
        #Boutons de navigation
        if dessiner_bouton(ecran, "JOUER", LARGEUR//2-150, 280, 300, 60, GRIS, VERT): reset_game(); EN_MENU, EN_JEU = False, True
        if dessiner_bouton(ecran, "BOUTIQUE", LARGEUR//2-150, 360, 300, 60, GRIS, VIOLET_BOUTIQUE): EN_MENU, EN_BOUTIQUE = False, True
        if dessiner_bouton(ecran, "QUITTER", LARGEUR//2-150, 440, 300, 60, GRIS, ROUGE): running = False

    # Écran boutique
    elif EN_BOUTIQUE:
        ecran.fill(NOIR); etoiles.update(); etoiles.draw(ecran)
        dessiner_encadre_ui(ecran, f"Bourse: {or_total} Gold", LARGEUR//2, 40, font_menu, JAUNE_OR, anchor="center")
        
        # Liste des vaisseaux de la boutique
        v_list = [
            {"nom": "NEBULA", "desc1": "Vaisseau de base", "desc2": "", "prix": 0, "img": controle.img_vaisseau},
            {"nom": "AEGIS", "desc1": "Vaisseau très résistant", "desc2": "(2 PV)", "prix": 250, "img": controle.img_vaisseau_solide},
            {"nom": "HYPERION", "desc1": "Vaisseau surpuissant", "desc2": "Tir rapide", "prix": 500, "img": controle.img_vaisseau_puissant}
        ]

        # Affichage des vaisseaux
        for i, v in enumerate(v_list):
            center_x = 140 + i * 260 
            # Nom du vaisseau
            txt_nom = font.render(v["nom"], True, BLANC)
            ecran.blit(txt_nom, txt_nom.get_rect(center=(center_x, 160)))
            
            # Image du vaisseau + cadenas si non possédé
            img_x = center_x - 40; img_y = 200
            if v["img"]:
                ecran.blit(v["img"], (img_x, img_y))
                if not possedes[i]: dessiner_cadenas(ecran, img_x, img_y)
            else: pygame.draw.rect(ecran, GRIS, (img_x, img_y, 80, 80))

            # Bouton acheter / équiper 
            btn_y = 310; btn_w = 160; btn_x = center_x - (btn_w // 2)
            if possedes[i]:
                txt_btn = "ACTUEL" if vaisseau_actif == i else "CHOISIR"
                col_btn = BLEU_EQUIPE if vaisseau_actif == i else VERT
                if dessiner_bouton(ecran, txt_btn, btn_x, btn_y, btn_w, 45, col_btn, BLANC):
                    vaisseau_actif = i; sauvegarder_data(vaisseau_actif, possedes)
            else:
                col_hover = VERT if or_total >= v["prix"] else ROUGE
                if dessiner_bouton(ecran, f"{v['prix']} G", btn_x, btn_y, btn_w, 45, GRIS, col_hover):
                    if or_total >= v["prix"]:
                        or_total -= v["prix"]; possedes[i] = True
                        sauvegarder_or(or_total); sauvegarder_data(vaisseau_actif, possedes)

            # Description du vaisseau
            txt_d1 = font_small.render(v["desc1"], True, GRIS_CLAIR)
            ecran.blit(txt_d1, txt_d1.get_rect(center=(center_x, 370)))
            if v["desc2"]:
                txt_d2 = font_small.render(v["desc2"], True, JAUNE_OR)
                ecran.blit(txt_d2, txt_d2.get_rect(center=(center_x, 395)))

        if dessiner_bouton(ecran, "RETOUR", LARGEUR//2-100, 530, 200, 50, GRIS, BLEU_FUTUR): EN_BOUTIQUE, EN_MENU = False, True

    # Écran de jeu
    elif EN_JEU:
        if not EN_PAUSE and not game_over:
            all_sprites.update()
            # Faire apparaître des ennemis
            while len(ennemis) < 8: ennemis.add(Ennemi(score)); all_sprites.add(ennemis.sprites()[-1])
            
            # Gestions des collisions balles / ennemis
            hits_dict = pygame.sprite.groupcollide(ennemis, balles, True, True)
            
            for hit_ennemi in hits_dict:
                if hit_ennemi.type == "rouge":
                    # Si l'ennemi rouge est passé la moitié de l'écran et que le joueur le touche, c'est game over
                    if hit_ennemi.rect.y > HAUTEUR // 2:
                        game_over = True
                    else:
                        score += 30
                        or_total += 10 #Gain bonus pour les rouges
                else:
                    score += 10
                    or_total += 3 #Gain normal 
                
                sauvegarder_or(or_total)

            # Collisions Joueur / Ennemis
            hits = pygame.sprite.spritecollide(joueur, ennemis, False, pygame.sprite.collide_mask)
            if hits:
                if joueur.hp > 1:
                    joueur.hp -= 1; joueur.message_rp_timer = 120
                    hits[0].kill() 
                else: 
                    game_over = True
                    if score > record: record = score; sauvegarder_record(record)
            
            # Affichage de l'écran de jeu
            ecran.fill(NOIR); all_sprites.draw(ecran)
            dessiner_ui_jeu(ecran, joueur, score, record, or_total)
            # Message de collision pour le vaisseau Aegis
            if joueur.message_rp_timer > 0:
                msg = font_alerte.render("L'aile droite a été touchée ! Prochaine collision fatale !", True, ROUGE)
                ecran.blit(msg, (LARGEUR//2 - msg.get_width()//2, HAUTEUR - 80))
                joueur.message_rp_timer -= 1
        
        # Écran de pause
        elif EN_PAUSE:
            voile = pygame.Surface((LARGEUR, HAUTEUR)); voile.set_alpha(150); ecran.blit(voile, (0,0))
            if dessiner_bouton(ecran, "Reprendre", LARGEUR//2-150, 250, 300, 50, GRIS, VERT): EN_PAUSE = False
            if dessiner_bouton(ecran, "Accueil", LARGEUR//2-150, 320, 300, 50, GRIS, ROUGE): EN_JEU, EN_MENU, EN_PAUSE = False, True, False

        # Écran de game over
        else: 
            ecran.fill(NOIR); all_sprites.draw(ecran)
            voile = pygame.Surface((LARGEUR, HAUTEUR)); voile.set_alpha(150); voile.fill((50,0,0)); ecran.blit(voile, (0,0))
            txt_go = font_titre.render("GAME OVER", True, ROUGE)
            ecran.blit(txt_go, txt_go.get_rect(center=(LARGEUR//2, HAUTEUR//2 - 50)))
            txt_info = font.render("'R' pour Rejouer  -  'Q' pour Accueil", True, BLANC)
            ecran.blit(txt_info, txt_info.get_rect(center=(LARGEUR//2, HAUTEUR//2 + 20)))
            if score >= record and score > 0:
                rec_txt = font_menu.render("NOUVEAU RECORD !", True, JAUNE_OR)
                ecran.blit(rec_txt, rec_txt.get_rect(center=(LARGEUR//2, HAUTEUR//2 + 80)))

    pygame.display.flip()
pygame.quit()