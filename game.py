import sys
import pygame
from random import choice
from enum import Enum

class GameObject(pygame.sprite.Sprite):
    """Classe de base pour tous les objets du jeu"""
    def __init__(self, x, y, taille, couleur):
        super().__init__()
        self.x = x
        self.y = y
        self.taille = taille
        self.couleur = couleur
        self.rectangle = pygame.Rect(self.x, self.y, self.taille[0], self.taille[1])
    
    def afficher(self, surface):
        pygame.draw.rect(surface, self.couleur, self.rectangle)
    
    def update_position(self, x, y):
        self.x = x
        self.y = y
        self.rectangle.x = x
        self.rectangle.y = y


class Ball(GameObject):
    """Classe pour la balle du jeu"""
    def __init__(self, x, y, taille):
        super().__init__(x, y, taille, pygame.Color("orange"))
        self.vitesse_x = 2
        self.vitesse_y = 5
        self.active = True


class Paddle(GameObject):
    """Classe pour la barre du joueur"""
    def __init__(self, x, y, taille):
        super().__init__(x, y, taille, pygame.Color("blue"))
        self.vitesse = 0
    
    def mouvement(self, vitesse):
        self.vitesse = vitesse
        self.rectangle.x += vitesse


class Brick(GameObject):
    """Classe pour les briques à détruire"""
    def __init__(self, x, y, taille):
        super().__init__(x, y, taille, pygame.Color("orange"))
        self.detruite = False

class GameState(Enum):
    """États possibles du jeu"""
    MENU = "menu"
    PLAYING = "playing"
    GAME_OVER = "game_over"


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        
        # Configuration de la fenêtre
        self.LARGEUR = 450
        self.HAUTEUR = 520
        self.fenetre = pygame.display.set_mode((self.LARGEUR, self.HAUTEUR))
        pygame.display.set_caption("Jeu ping pong by Alec")
        
        # Horloge et état du jeu
        self.temps = pygame.time.Clock()
        self.jeu_encours = True
        self.etat_jeu = GameState.PLAYING
        
        # Initialisation des objets du jeu
        self.init_game_objects()
        
        # Polices et textes
        self.init_fonts()
        
        # Images et sons
        self.init_assets()
        
        # Score
        self.score = 0
        self.meilleur_score = 0
    
    def init_game_objects(self):
        """Initialise tous les objets du jeu"""
        # Barre du joueur
        self.barre = Paddle(135, 500, [100, 10])
        
        # Balle
        positions_x = [1, 100, 250, 350]
        position_initiale = choice(positions_x)
        self.balle = Ball(position_initiale, 100, [50, 50])
        
        # Création de plusieurs briques
        self.briques = []
        self.creer_briques()
        
        # Limites du jeu
        self.mur = pygame.Rect(0, 0, self.LARGEUR, self.HAUTEUR)
    
    def creer_briques(self):
        """Crée une grille de briques"""
        brique_largeur = 40
        brique_hauteur = 20
        espacement = 5
        lignes = 4
        colonnes = 8
        
        # Calcule la position de départ pour centrer les briques
        largeur_totale = colonnes * (brique_largeur + espacement) - espacement
        position_x_depart = (self.LARGEUR - largeur_totale) // 2
        position_y_depart = 50
        
        for ligne in range(lignes):
            for colonne in range(colonnes):
                x = position_x_depart + colonne * (brique_largeur + espacement)
                y = position_y_depart + ligne * (brique_hauteur + espacement)
                
                # Change la couleur selon la ligne
                couleurs = [pygame.Color("red"), pygame.Color("orange"), pygame.Color("yellow"), pygame.Color("green")]
                couleur = couleurs[ligne % len(couleurs)]
                
                brique = Brick(x, y, [brique_largeur, brique_hauteur])
                brique.couleur = couleur
                brique.points = (lignes - ligne) * 5  # Plus de points pour les briques du haut
                self.briques.append(brique)
    
    def init_fonts(self):
        """Initialise les polices et textes"""
        self.font_message = pygame.font.SysFont("arial", 45, True)
        self.font_consigne = pygame.font.SysFont("arial", 25, True)
        self.font_score = pygame.font.SysFont("arial", 25, True)
    
    def init_assets(self):
        """Charge les images et sons"""
        try:
            self.fond = pygame.image.load("font.jpg")
        except:
            self.fond = None
            print("Attention: font.jpg non trouvé")
        
        try:
            self.son_collision = pygame.mixer.Sound("click.ogg")
        except:
            self.son_collision = None
            print("Attention: click.ogg non trouvé")

    def update_ball_physics(self):
        """Met à jour la position de la balle et gère les collisions"""
        if self.etat_jeu != GameState.PLAYING:
            return
        
        # Déplacement de la balle
        self.balle.rectangle.x += self.balle.vitesse_x
        self.balle.rectangle.y += self.balle.vitesse_y
        
        # Collision avec les murs gauche et droit
        if self.balle.rectangle.left <= 0 or self.balle.rectangle.right >= self.LARGEUR:
            self.balle.vitesse_x *= -1
            self.balle.rectangle.x = max(0, min(self.balle.rectangle.x, self.LARGEUR - self.balle.rectangle.width))
        
        # Collision avec le mur haut
        if self.balle.rectangle.top <= 0:
            self.balle.vitesse_y *= -1
            self.balle.rectangle.y = 0
        
        # Collision avec la barre
        if self.balle.rectangle.colliderect(self.barre.rectangle):
            if self.balle.rectangle.bottom >= self.barre.rectangle.top and self.balle.vitesse_y > 0:
                self.balle.vitesse_y *= -1
                self.balle.rectangle.bottom = self.barre.rectangle.top
                
                # Effet de l'angle de frappe
                centre_barre = self.barre.rectangle.centerx
                centre_balle = self.balle.rectangle.centerx
                difference = centre_balle - centre_barre
                
                # Ajuste la vitesse horizontale selon l'impact
                self.balle.vitesse_x = difference // 10
                
                # Limite la vitesse horizontale
                self.balle.vitesse_x = max(-8, min(8, self.balle.vitesse_x))
                
                # Ajoute des points
                self.score += 2
                if self.son_collision:
                    self.son_collision.play()
        
        # Collision avec les briques
        for brique in self.briques[:]:  # Copie de la liste pour pouvoir la modifier pendant l'itération
            if not brique.detruite and self.balle.rectangle.colliderect(brique.rectangle):
                brique.detruite = True
                self.score += brique.points
                if self.son_collision:
                    self.son_collision.play()
                
                # Inverse la direction de la balle
                self.balle.vitesse_y *= -1
                
                # Vérifie si toutes les briques sont détruites
                if all(b.detruite for b in self.briques):
                    self.victoire()
        
        # Game over si la balle tombe en bas
        if self.balle.rectangle.top > self.HAUTEUR:
            self.etat_jeu = GameState.GAME_OVER
            if self.score > self.meilleur_score:
                self.meilleur_score = self.score

    def reset_game(self):
        """Réinitialise le jeu pour une nouvelle partie"""
        self.score = 0
        self.etat_jeu = GameState.PLAYING
        self.init_game_objects()
    
    def victoire(self):
        """Gère la victoire quand toutes les briques sont détruites"""
        self.etat_jeu = GameState.GAME_OVER
        # Bonus de victoire
        self.score += 100
        if self.score > self.meilleur_score:
            self.meilleur_score = self.score
    
    def draw_ui(self):
        """Dessine l'interface utilisateur"""
        # Affiche le score
        score_text = self.font_score.render(f"SCORE: {self.score}", True, pygame.Color("red"))
        self.fenetre.blit(score_text, (0, 0))
        
        # Affiche le meilleur score
        meilleur_score_text = self.font_score.render(f"Meilleur: {self.meilleur_score}", True, pygame.Color("red"))
        self.fenetre.blit(meilleur_score_text, (self.LARGEUR - 150, 0))
        
        # Affiche le message de game over ou de victoire
        if self.etat_jeu == GameState.GAME_OVER:
            # Vérifie si c'est une victoire
            briques_restantes = sum(1 for b in self.briques if not b.detruite)
            
            if briques_restantes == 0:
                # Message de victoire
                victory_text = self.font_message.render("VICTOIRE !", True, pygame.Color("green"))
                text_rect = victory_text.get_rect(center=(self.LARGEUR // 2, self.HAUTEUR // 2 - 50))
                self.fenetre.blit(victory_text, text_rect)
                
                bonus_text = self.font_consigne.render("Bonus: +100 points!", True, pygame.Color("gold"))
                bonus_rect = bonus_text.get_rect(center=(self.LARGEUR // 2, self.HAUTEUR // 2))
                self.fenetre.blit(bonus_text, bonus_rect)
            else:
                # Message de défaite
                game_over_text = self.font_message.render("Vous avez perdu", True, pygame.Color("red"))
                text_rect = game_over_text.get_rect(center=(self.LARGEUR // 2, self.HAUTEUR // 2 - 50))
                self.fenetre.blit(game_over_text, text_rect)
            
            restart_text = self.font_consigne.render("Appuyer sur F1 pour recommencer", True, pygame.Color("blue"))
            restart_rect = restart_text.get_rect(center=(self.LARGEUR // 2, self.HAUTEUR // 2 + 50))
            self.fenetre.blit(restart_text, restart_rect)
    
    def handle_events(self):
        """Gère les événements du jeu"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.jeu_encours = False
                return
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.barre.vitesse = -5
                elif event.key == pygame.K_RIGHT:
                    self.barre.vitesse = 5
                elif event.key == pygame.K_F1 and self.etat_jeu == GameState.GAME_OVER:
                    self.reset_game()
            
            if event.type == pygame.KEYUP:
                if event.key in [pygame.K_LEFT, pygame.K_RIGHT]:
                    self.barre.vitesse = 0

    def boucle_principale(self):
        """Boucle principale du jeu"""
        while self.jeu_encours:
            # Gère les événements
            self.handle_events()
            
            # Met à jour la logique du jeu
            if self.etat_jeu == GameState.PLAYING:
                self.update_ball_physics()
                self.barre.mouvement(self.barre.vitesse)
                self.barre.rectangle.clamp_ip(self.mur)
            
            # Dessine tout
            self.draw()
            
            # Limite le FPS
            self.temps.tick(60)
    
    def draw(self):
        """Dessine tous les éléments du jeu"""
        # Efface l'écran
        self.fenetre.fill(pygame.Color("white"))
        
        # Dessine le fond si disponible
        if self.fond:
            self.fenetre.blit(self.fond, (-170, 0))
        
        # Dessine les bordures
        pygame.draw.rect(self.fenetre, pygame.Color("yellow"), self.mur, 1)
        
        # Dessine les objets du jeu
        for brique in self.briques:
            if not brique.detruite:
                brique.afficher(self.fenetre)
        
        self.balle.afficher(self.fenetre)
        self.barre.afficher(self.fenetre)
        
        # Dessine l'interface
        self.draw_ui()
        
        # Met à jour l'affichage
        pygame.display.flip()


if __name__ == "__main__":
    jeu = Game()
    jeu.boucle_principale()
    pygame.quit()
    sys.exit()
