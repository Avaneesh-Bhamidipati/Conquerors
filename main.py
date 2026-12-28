import pygame
import math
import random
import asyncio
pygame.init()    
my_font = pygame.font.SysFont('Comic Sans MS', 30)
size = 5
screen = pygame.display.set_mode((1000,1000))
still_playing  = True
choosing_num_of_players = True
choosing_color_of_players = False
choosing_placement_of_players = False
conquer = False
stay = False
game = False
waiting_after_conquest = False
game_Paused = False
play_again = False
game_over_messages = []
conquest_notice = None
hill_color = (139, 69, 19)
HILL_CELLS = {(5, 5), (5, 6), (6, 5), (6, 6)}
quit_button_rect = pygame.Rect(400, 600, 200, 100)
resume_button_rect = pygame.Rect(400, 450, 200, 100)
restart_button_rect = pygame.Rect(400, 750, 200, 100)
# Defines the process for which part of the while loop to go too when the game is paused
def game_paused():
    global  waiting_after_conquest, conquer, stay, choosing_num_of_players, choosing_color_of_players, choosing_placement_of_players,game
    choosing_num_of_players = False
    choosing_color_of_players = False
    choosing_placement_of_players = False
    conquer = False
    stay = False
    game = False
# Defines the process for which part of the while loop to go too when the game is resumed
def game_resumed():
    global  waiting_after_conquest, conquer, stay, choosing_num_of_players, choosing_color_of_players, choosing_placement_of_players,game, states_before_pause
    choosing_num_of_players = states_before_pause["choosing_num_of_players"]
    choosing_color_of_players = states_before_pause["choosing_color_of_players"]
    choosing_placement_of_players = states_before_pause["choosing_placement_of_players"]
    conquer = states_before_pause["conquer"]
    stay = states_before_pause["stay"]
    game = states_before_pause["game"]
#restarts the game
def restart_game():
    global still_playing, hill_color, choosing_num_of_players, choosing_color_of_players, choosing_placement_of_players, conquer, stay, game, waiting_after_conquest, game_Paused, dict_of_players, current_player_index, game_over_messages, conquest_notice
    still_playing = True
    choosing_num_of_players = True
    choosing_color_of_players = False
    choosing_placement_of_players = False
    conquer = False
    stay = False
    game = False
    waiting_after_conquest = False
    game_Paused = False
    dict_of_players = {}
    current_player_index = 0
    game_over_messages = []
    conquest_notice = None
    hill_color = (139, 69, 19)
def check_win():
    global play_again, game, game_over_messages, numOfPlayers
    if all(dict_of_players[f"p{i + 1}"]["land"] == 0 for i in range(numOfPlayers) if i != current_player_index): #Checks to see if the player has conquered all other players, and shows that they won
        game_over_messages = [f'Player {current_player_index + 1} wins!']
    elif occupied_cells := {cell for player in dict_of_players.values() for cell in player.get("owned_cells", set())}: #If there are more than 1 players left when all land is conquered, checks to see who has the most land out of all of them
        if len(occupied_cells) == 144:
            finding_winner = max(dict_of_players.items(), key=lambda item: item[1]["land"])
            winner_data = finding_winner[1]
            game_over_messages = [
                'All land is occupied! Game over!',
                f'{winner_data["name"]} wins with {winner_data["land"]} land!',
            ]
        else:
            return False
    else:
        return False
    game = False
    play_again = True
    return True
#updates the current hill owners
def update_hill_owners(players):
    """Give hill_owner only to the sole player with the most hill cells."""
    hill_counts = {}
    #Gets the # of owned hills cells inside each players data
    for player_key, data in players.items():
        owned_hill_cells = set(data.get("owned_cells", set())) & HILL_CELLS
        data["owned_hill_cells"] = owned_hill_cells
        hill_counts[player_key] = len(owned_hill_cells)
        data["hill_owner"] = False
    #checks to see which players have the most amount of hill cells owned
    highest_count = max(hill_counts.values(), default=0)
    leaders = [player_key for player_key, count in hill_counts.items() if count == highest_count]
    #assigns the king of the hill.
    if highest_count > 0 and len(leaders) == 1:
        players[leaders[0]]["hill_owner"] = True
        hill_owner_surface = my_font.render(f'{players[leaders[0]]["name"]} is the king of the hill!', False, (255, 255, 255))
        hill_owner_rect = hill_owner_surface.get_rect(center=(500, 250))
        screen.blit(hill_owner_surface, hill_owner_rect)


def draw_transparent_button(target_surface, rect, text, is_hovered, text_y_align):
    # 1. Create a temporary alpha surface matching the button's size
    btn_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
    
    # 2. Adjust transparency and color based on hover state (Alpha: 0-255)
    bg_color = (70, 140, 255, 220) if is_hovered else (40, 40, 50, 160)
    border_color = (0, 0, 0, 0) if is_hovered else (180, 180, 180, 150)
    
    # 3. Draw background and border onto the local surface (at 0, 0)
    local_rect = btn_surf.get_rect()
    pygame.draw.rect(btn_surf, bg_color, local_rect, border_radius=12)
    pygame.draw.rect(btn_surf, border_color, local_rect, width=10, border_radius=12)
    
    # 4. Render and center the button text
    text_surf = my_font.render(text, False, (255, 255, 255))
    text_rect = text_surf.get_rect(center=(local_rect.center[0], local_rect.center[1]+text_y_align))
    btn_surf.blit(text_surf, text_rect)
    
    # 5. Blit the finished button onto the screen at its actual position
    target_surface.blit(btn_surf, rect.topleft)

def is_adjacent_to_owned(cell, owned_cells):
    x, y = cell
    return any((x + dx, y + dy) in owned_cells for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)))

def advance_to_next_living_player():
    global current_player_index
    for _ in range(numOfPlayers):
        current_player_index = (current_player_index + 1) % numOfPlayers
        player_key = f"p{current_player_index + 1}"
        if dict_of_players[player_key]["land"] > 0:
            return
#the amin while loop, inside a function that allows me to host this pygame file through websites and github webpages
async def main():
    global conquer_result, still_playing, choosing_num_of_players, choosing_color_of_players, choosing_placement_of_players, conquer, stay, game, waiting_after_conquest, game_Paused, dict_of_players, current_player_index,states_before_pause,play_again,hill_color,numOfPlayers,conquest_notice
    current_player_index = 0
    while still_playing:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                still_playing = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    still_playing = False
                if event.key == pygame.K_p:
                    if game_Paused:
                        game_Paused = False
                        game_resumed()
                    else:
                        states_before_pause = {
                            "choosing_num_of_players": choosing_num_of_players,
                            "choosing_color_of_players": choosing_color_of_players,
                            "choosing_placement_of_players": choosing_placement_of_players,
                            "conquer": conquer,
                            "stay": stay,
                            "game": game,
                            "waiting_after_conquest": waiting_after_conquest,
                        }
                        game_Paused = True
                        game_paused()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                waiting_before_event = waiting_after_conquest
                conquering_before_event = conquer
                staying_before_event = stay
                if game_Paused:
                    if mouse_pos[0] > resume_button_rect.left and mouse_pos[0] < resume_button_rect.right and mouse_pos[1] > resume_button_rect.top and mouse_pos[1] < resume_button_rect.bottom:
                        game_Paused = False
                        game_resumed()
                    elif mouse_pos[0] > quit_button_rect.left and mouse_pos[0] < quit_button_rect.right and mouse_pos[1] > quit_button_rect.top and mouse_pos[1] < quit_button_rect.bottom:
                        still_playing = False
                    elif mouse_pos[0] > restart_button_rect.left and mouse_pos[0] < restart_button_rect.right and mouse_pos[1] > restart_button_rect.top and mouse_pos[1] < restart_button_rect.bottom:
                        restart_game()
                elif waiting_after_conquest:
                    advance_to_next_living_player()
                    waiting_after_conquest = False
                    conquest_notice = None
                elif conquer:
                    grid_start = 50
                    cell_size = 75
                    grid_x = (mouse_pos[0] - grid_start) // cell_size
                    grid_y = (mouse_pos[1] - grid_start) // cell_size
                    if 0 <= grid_x < 12 and 0 <= grid_y < 12:
                        player_key = f"p{current_player_index + 1}"
                        cell = (grid_x, grid_y)
                        owned_cells = dict_of_players[player_key]["owned_cells"]
                        occupied_cells = {
                            owned_cell
                            for player in dict_of_players.values()
                            for owned_cell in player.get("owned_cells", set())
                        }
                        if is_adjacent_to_owned(cell, owned_cells) and cell not in occupied_cells and dict_of_players[player_key][f"{player_key}_troops"] >= 100:
                            owned_cells.add(cell)
                            dict_of_players[player_key]["land"] += 1
                            dict_of_players[player_key][f"{player_key}_troops"] -= 100
                            conquer_result = "Land Conquered! Please Click to continue."
                            update_hill_owners(dict_of_players)
                            hill_color = dict_of_players[player_key][f"{player_key}_color"] if dict_of_players[player_key]["hill_owner"] else hill_color
                            conquer = False 
                            waiting_after_conquest = True
                        elif is_adjacent_to_owned(cell, owned_cells) and cell in occupied_cells:
                            occupied_by = None
                            for player, data in dict_of_players.items():
                                if cell in data.get("owned_cells", set()):
                                    occupied_by = player
                                    break
                                    
                            PlayerNumForConquer = random.randint(1, 100)
                            PlayerNumForDefend = random.randint(1, 100)
                            if occupied_by:
                                if PlayerNumForConquer > PlayerNumForDefend and dict_of_players[player_key][f"{player_key}_troops"] >= 300:
                                    dict_of_players[occupied_by]["owned_cells"].remove(cell)
                                    dict_of_players[occupied_by]["land"] -= 1
                                    owned_cells.add(cell)
                                    dict_of_players[player_key]["land"] += 1
                                    dict_of_players[player_key][f"{player_key}_troops"] -= random.randint(100, 300) + 0.01 * dict_of_players[player_key][f"{player_key}_troops"]
                                    dict_of_players[occupied_by][f"{occupied_by}_troops"] -= random.randint(50, 100) + 0.01 * dict_of_players[occupied_by][f"{occupied_by}_troops"]
                                    conquer_result = "Land Conquered! Please Click to continue."
                                    update_hill_owners(dict_of_players)
                                    hill_color = dict_of_players[player_key][f"{player_key}_color"] if dict_of_players[player_key]["hill_owner"] else hill_color
                                    if dict_of_players[occupied_by]["land"] == 0:
                                        conquest_notice = f'{dict_of_players[occupied_by]["name"]} has been eliminated!'
                                    conquer = False 
                                    waiting_after_conquest = True
                                elif PlayerNumForConquer <= PlayerNumForDefend and dict_of_players[player_key][f"{player_key}_troops"] >= 300:
                                    conquer_result = "Failed to Conquer Land! Please Click to continue."
                                    dict_of_players[player_key][f"{player_key}_troops"] -= random.randint(100, 300) + 0.01 * dict_of_players[player_key][f"{player_key}_troops"]
                                    dict_of_players[occupied_by][f"{occupied_by}_troops"] -= random.randint(50, 100) + 0.01 * dict_of_players[occupied_by][f"{occupied_by}_troops"]
                                    conquer = False 
                                    waiting_after_conquest = True
                        else:   
                            conquer = False
                elif stay:
                    troops_to_add = dict_of_players[f"p{current_player_index + 1}"][f"p{current_player_index + 1}_troops"]*0.1 + 100*dict_of_players[f"p{current_player_index + 1}"]["land"] + (1000 if dict_of_players[f"p{current_player_index + 1}"]["hill_owner"] else 0)
                    dict_of_players[f"p{current_player_index + 1}"][f"p{current_player_index + 1}_troops"] += troops_to_add
                    advance_to_next_living_player()
                    stay = False
                if choosing_num_of_players:
                    if mouse_pos[0] > choose_2_rect.left - 10 and mouse_pos[0] < choose_2_rect.right + 10 and mouse_pos[1] > choose_2_rect.top and mouse_pos[1] < choose_2_rect.bottom + 5:
                                dict_of_players = {
                                                    "p1": {"name": "Player 1", "p1_troops": 1000, "p1_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1},
                                                    "p2": {"name": "Player 2", "p2_troops": 1000, "p2_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1}
                                                }
                                numOfPlayers = 2
                                choosing_num_of_players = False
                                choosing_color_of_players = True
                    elif mouse_pos[0] > choose_3_rect.left - 10 and mouse_pos[0] < choose_3_rect.right + 10 and mouse_pos[1] > choose_3_rect.top and mouse_pos[1] < choose_3_rect.bottom + 5:
                        dict_of_players = {
                                            "p1": {"name": "Player 1", "p1_troops": 1000, "p1_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1},
                                            "p2": {"name": "Player 2", "p2_troops": 1000, "p2_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1},
                                            "p3": {"name": "Player 3", "p3_troops": 1000, "p3_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1}
                                        }
                        numOfPlayers = 3
                        choosing_num_of_players = False
                        choosing_color_of_players = True
                    elif mouse_pos[0] > choose_4_rect.left - 10 and mouse_pos[0] < choose_4_rect.right + 10 and mouse_pos[1] > choose_4_rect.top and mouse_pos[1] < choose_4_rect.bottom + 5:
                        dict_of_players = {
                                            "p1": {"name": "Player 1", "p1_troops": 1000, "p1_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1},
                                            "p2": {"name": "Player 2", "p2_troops": 1000, "p2_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1},
                                            "p3": {"name": "Player 3", "p3_troops": 1000, "p3_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1},
                                            "p4": {"name": "Player 4", "p4_troops": 1000, "p4_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1}
                                        }   
                        numOfPlayers = 4
                        choosing_num_of_players = False
                        choosing_color_of_players = True
                    elif mouse_pos[0] > choose_5_rect.left - 10 and mouse_pos[0] < choose_5_rect.right + 10 and mouse_pos[1] > choose_5_rect.top and mouse_pos[1] < choose_5_rect.bottom + 5:
                        dict_of_players = {
                                            "p1": {"name": "Player 1", "p1_troops": 1000, "p1_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1},
                                            "p2": {"name": "Player 2", "p2_troops": 1000, "p2_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1},
                                            "p3": {"name": "Player 3", "p3_troops": 1000, "p3_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1},
                                            "p4": {"name": "Player 4", "p4_troops": 1000, "p4_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1},
                                            "p5": {"name": "Player 5", "p5_troops": 1000, "p5_color": '',"hill_owner": False, "owned_hill_cells": set(), "owned_cells": set(), "land": 1}
                                        }
                        numOfPlayers = 5
                        choosing_num_of_players = False
                        choosing_color_of_players = True
                elif choosing_color_of_players:
                    for color_index, color_rect in enumerate(color_rects):
                        if color_rect.collidepoint(mouse_pos):
                            player_key = f"p{current_player_index + 1}"
                            dict_of_players[player_key][f"{player_key}_color"] = colors[color_index]
                            current_player_index += 1
                            if current_player_index == numOfPlayers:
                                choosing_color_of_players = False
                                choosing_placement_of_players = True
                                current_player_index = 0
                                break
                elif choosing_placement_of_players:
                    grid_start = 50
                    cell_size = 75
                    grid_x = (mouse_pos[0] - grid_start) // cell_size
                    grid_y = (mouse_pos[1] - grid_start) // cell_size
                    if ((0 <= grid_x < 12 and 9 <= grid_y < 12)
                            or (0 <= grid_x <= 3 and 0 <= grid_y < 12)
                            or (0 <= grid_x < 12 and 0 <= grid_y <= 3)
                            or (9 <= grid_x < 12 and 0 <= grid_y < 12)):
                        player_key = f"p{current_player_index + 1}"
                        cell = (grid_x, grid_y)
                        if all(cell not in player.get("owned_cells", set()) for player in dict_of_players.values()):
                            dict_of_players[player_key]["placement"] = cell
                            dict_of_players[player_key]["owned_cells"] = {cell}
                            dict_of_players[player_key]["land"] = 1
                            current_player_index += 1
                            if current_player_index == numOfPlayers:
                                choosing_placement_of_players = False
                                current_player_index = 0
                                game = True
                elif game and not waiting_before_event and not conquering_before_event and not staying_before_event and not game_Paused:
                    if mouse_pos[0] > conquer_button_rect.left and mouse_pos[0] < conquer_button_rect.right and mouse_pos[1] > conquer_button_rect.top and mouse_pos[1] < conquer_button_rect.bottom:
                        conquer = True
                        stay = False
                    elif mouse_pos[0] > stay_button_rect.left and mouse_pos[0] < stay_button_rect.right and mouse_pos[1] > stay_button_rect.top and mouse_pos[1] < stay_button_rect.bottom:
                        stay = True
                        conquer = False
                elif play_again:
                    if mouse_pos[0]>yesrect.left and mouse_pos[0] < yesrect.right and mouse_pos[1] > yesrect.top and mouse_pos[1] < yesrect.bottom:
                        play_again = False
                        restart_game()
                    elif mouse_pos[0]>norect.left and mouse_pos[0] < norect.right and mouse_pos[1] > norect.top and mouse_pos[1] < norect.bottom:
                        still_playing = False
            

        if choosing_num_of_players:
            screen.fill((100,200, 100))
            welcome_surface = my_font.render('Welcome to Conqurors', False, (0, 0, 0))
            welcome_rect = welcome_surface.get_rect(center=(500, 200))
            welcome_surface2 = my_font.render('Please choose the number of players:', False, (0, 0, 0))
            welcome_rect2 = welcome_surface2.get_rect(center=(500, 350))
            screen.blit(welcome_surface, welcome_rect)
            screen.blit(welcome_surface2, welcome_rect2)
            choose_2 = my_font.render('2 ', False, (255, 255, 255))
            choose_2_rect = choose_2.get_rect(center=(325, 500))
            pygame.draw.rect(screen, (0, 0, 0), ( choose_2_rect.left - 10, choose_2_rect.top , choose_2_rect.width + 10, choose_2_rect.height + 5))
            screen.blit(choose_2, choose_2_rect)
            choose_3 = my_font.render('3 ', False, (255, 255, 255))
            choose_3_rect = choose_3.get_rect(center=(450, 500))
            pygame.draw.rect(screen, (0, 0, 0), ( choose_3_rect.left - 10, choose_3_rect.top , choose_3_rect.width + 10, choose_3_rect.height + 5))
            screen.blit(choose_3, choose_3_rect)
            choose_4 = my_font.render('4 ', False, (255, 255, 255))
            choose_4_rect = choose_4.get_rect(center=(575, 500))
            pygame.draw.rect(screen, (0 , 0, 0), ( choose_4_rect.left - 10, choose_4_rect.top , choose_4_rect.width + 10, choose_4_rect.height + 5))
            screen.blit(choose_4, choose_4_rect)
            choose_5 = my_font.render('5 ', False, (255, 255, 255))
            choose_5_rect = choose_5.get_rect(center=(700, 500))
            pygame.draw.rect(screen, (0, 0, 0), ( choose_5_rect.left - 10, choose_5_rect.top , choose_5_rect.width + 10, choose_5_rect.height + 5))
            screen.blit(choose_5, choose_5_rect)
            pygame.display.flip()
        if choosing_color_of_players:
            screen.fill((100,200, 100))
            welcome_surface = my_font.render('Welcome to Conqurors', False, (0, 0, 0))
            welcome_rect = welcome_surface.get_rect(center=(500, 200))
            welcome_surface2 = my_font.render(f'Choose color for Player {current_player_index + 1}:', False, (0, 0, 0))
            welcome_rect2 = welcome_surface2.get_rect(center=(500, 350))
            screen.blit(welcome_surface, welcome_rect)
            screen.blit(welcome_surface2, welcome_rect2)
            colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 165, 0)]
            color_rects = [pygame.Rect(200 + i * 150, 500, 100, 100) for i in range(0,5)]
            pygame.draw.rect(screen, colors[0], color_rects[0])
            pygame.draw.rect(screen, colors[1], color_rects[1])
            pygame.draw.rect(screen, colors[2], color_rects[2])
            pygame.draw.rect(screen, colors[3], color_rects[3])
            pygame.draw.rect(screen, colors[4], color_rects[4])
            pygame.display.flip()
        if choosing_placement_of_players:
            screen.fill((100,200,100))
            welcome_surface = my_font.render('Welcome to Conqurors', False, (0, 0, 0))
            welcome_rect = welcome_surface.get_rect(center=(500, 200))
            welcome_surface2 = my_font.render(f'Choose starting placement for Player {current_player_index + 1}:', False, (0, 0, 0))
            welcome_rect2 = welcome_surface2.get_rect(center=(500, 350))
            pygame.draw.line(screen, (0, 0, 0), (50, 50), (950, 50), 5)
            pygame.draw.line(screen, (0, 0, 0), (50, 50), (50, 950), 5)
            pygame.draw.line(screen, (0, 0, 0), (50, 950), (950, 950), 5)
            pygame.draw.line(screen, (0, 0, 0), (950, 50), (950, 950), 5)
            grid_start = 50
            grid_size = 900
            cell_size = 75
            for offset in range(cell_size, grid_size, cell_size):
                x = grid_start + offset
                y = grid_start + offset
                pygame.draw.line(screen, (0, 0, 0), (x, grid_start), (x, grid_start + grid_size), 1)
                pygame.draw.line(screen, (0, 0, 0), (grid_start, y), (grid_start + grid_size, y), 1)
            hill = pygame.rect.Rect(450, 450, 100, 100) 
            pygame.draw.rect(screen, hill_color, hill)  
            hill_border = pygame.rect.Rect(450, 450, 100, 100)
            pygame.draw.rect(screen, (0, 0, 0), hill_border, 5) 
            ahill = pygame.rect.Rect(475, 500, 50, 50)
            pygame.draw.arc(screen, (0, 0, 0), ahill, 0, math.pi, width=5)
            pygame.draw.line(screen, (0, 0, 0), (500, 500), (500, 465), 5)
            pygame.draw.line(screen, (0, 0, 0), (500, 480), (510, 480), 5)
            pygame.draw.line(screen, (0, 0, 0), (500, 465), (510, 480), 5)
            screen.blit(welcome_surface, welcome_rect)  
            screen.blit(welcome_surface2, welcome_rect2)
            pygame.display.flip()     
        if game:
            screen.fill((100,200,100))
            pygame.draw.line(screen, (0, 0, 0), (50, 50), (950, 50), 5)
            pygame.draw.line(screen, (0, 0, 0), (50, 50), (50, 950), 5)
            pygame.draw.line(screen, (0, 0, 0), (50, 950), (950, 950), 5)
            pygame.draw.line(screen, (0, 0, 0), (950, 50), (950, 950), 5)
            grid_start = 50
            grid_size = 900
            cell_size = 75
            for offset in range(cell_size, grid_size, cell_size):
                x = grid_start + offset
                y = grid_start + offset
                pygame.draw.line(screen, (0, 0, 0), (x, grid_start), (x, grid_start + grid_size), 1)
                pygame.draw.line(screen, (0, 0, 0), (grid_start, y), (grid_start + grid_size, y), 1)
            for i in range(numOfPlayers):
                player_key = f"p{i + 1}"
                color = dict_of_players[player_key][f"{player_key}_color"]
                for owned_cell in dict_of_players[player_key]["owned_cells"]:
                    pygame.draw.rect(screen, color, (grid_start + owned_cell[0] * cell_size, grid_start + owned_cell[1] * cell_size, cell_size, cell_size))
                    pygame.draw.rect(screen, (0, 0, 0), (grid_start + owned_cell[0] * cell_size, grid_start + owned_cell[1] * cell_size, cell_size, cell_size), 1)
            hill = pygame.rect.Rect(450, 450, 100, 100) 
            pygame.draw.rect(screen, hill_color, hill)  
            hill_border = pygame.rect.Rect(450, 450, 100, 100)
            pygame.draw.rect(screen, (0, 0, 0), hill_border, 5) 
            ahill = pygame.rect.Rect(475, 500, 50, 50)
            pygame.draw.arc(screen, (0, 0, 0), ahill, 0, math.pi, width=5)
            pygame.draw.line(screen, (0, 0, 0), (500, 500), (500, 465), 5)
            pygame.draw.line(screen, (0, 0, 0), (500, 480), (510, 480), 5)
            pygame.draw.line(screen, (0, 0, 0), (500, 465), (510, 480), 5)
            if waiting_after_conquest:
                if conquest_notice:
                    notice_surface = my_font.render(conquest_notice, False, (255, 255, 255))
                    notice_rect = notice_surface.get_rect(center=(500, 150))
                    screen.blit(notice_surface, notice_rect)
                    continue_surface = my_font.render('Click to continue.', False, (255, 255, 255))
                    continue_rect = continue_surface.get_rect(center=(500, 190))
                    screen.blit(continue_surface, continue_rect)
                else:
                    conquered_surface = my_font.render(conquer_result, False, (255, 255, 255))
                    conquered_rect = conquered_surface.get_rect(center=(500, 150))
                    screen.blit(conquered_surface, conquered_rect)
            elif conquer:
                choose = my_font.render('Choose a cell to conquer:', False, (255, 255, 255))
                choose_rect = choose.get_rect(center=(500, 150))
                screen.blit(choose, choose_rect)
            else:
                if dict_of_players[f"p{current_player_index + 1}"]["land"] == 0:
                    advance_to_next_living_player()
                pause_overlay = pygame.Surface((1000,1000 ), pygame.SRCALPHA)
                pause_overlay.fill((0, 0, 0, 150))
                screen.blit(pause_overlay, (0, 0))
                command_surface = my_font.render(f'Player {current_player_index + 1}\'s turn', False, (255, 255, 255))
                command_rect = command_surface.get_rect(center=(500, 100))
                screen.blit(command_surface, command_rect)
                choose_move_surface = my_font.render('Choose your move:', False, (255, 255, 255))
                choose_move_rect = choose_move_surface.get_rect(center=(500, 150))
                screen.blit(choose_move_surface, choose_move_rect)
                conquer_button_rect = pygame.Rect(200, 225, 225, 600)
                stay_button_rect = pygame.Rect(575, 225, 225, 600)
                amount_of_troops = dict_of_players[f"p{current_player_index + 1}"][f"p{current_player_index + 1}_troops"]
                troops_surface = my_font.render(f'Troops: {int(amount_of_troops)}', False, (255, 255, 255))
                troops_rect = troops_surface.get_rect(center=(500, 175))
                screen.blit(troops_surface, troops_rect)
                draw_transparent_button(screen, conquer_button_rect, 'Conquer', conquer_button_rect.collidepoint(mouse_pos),200)
                draw_transparent_button(screen, stay_button_rect, 'Stay', stay_button_rect.collidepoint(mouse_pos),200)
            pygame.display.flip()
            check_win()
        if game_Paused:
            pause_overlay = pygame.Surface((1000,1000 ), pygame.SRCALPHA)
            pause_overlay.fill((0, 0, 0, 150))
            screen.blit(pause_overlay, (0, 0))
            pause_surface = my_font.render('Game Paused', False, (255, 255, 255))
            pause_rect = pause_surface.get_rect(center=(500, 250))
            screen.blit(pause_surface, pause_rect)
            draw_transparent_button(screen, quit_button_rect, 'Quit', quit_button_rect.collidepoint(mouse_pos),0)
            draw_transparent_button(screen, resume_button_rect, 'Resume', resume_button_rect.collidepoint(mouse_pos),0)
            draw_transparent_button(screen, restart_button_rect, 'Restart', restart_button_rect.collidepoint(mouse_pos),0)
            pygame.display.flip()
        if play_again:
            if conquest_notice:
                notice_surface = my_font.render(conquest_notice, False, (255, 255, 255))
                notice_rect = notice_surface.get_rect(center=(500, 150))
                screen.blit(notice_surface, notice_rect)
            for index, message in enumerate(game_over_messages):
                message_surface = my_font.render(message, False, (255, 255, 255))
                message_rect = message_surface.get_rect(center=(500, 200 + index + 50))
                screen.blit(message_surface, message_rect)
            play_again_surface = my_font.render('Play again? (Y/N)', False, (255, 255, 255))
            play_again_rect = play_again_surface.get_rect(center=(500, 300))
            screen.blit(play_again_surface, play_again_rect)
            yesrect = pygame.Rect(400, 350, 100, 50)
            norect = pygame.Rect(500, 350, 100, 50)
            draw_transparent_button(screen, yesrect, 'Yes', yesrect.collidepoint(mouse_pos),0)
            draw_transparent_button(screen, norect, 'No', norect.collidepoint(mouse_pos),0)
            pygame.display.flip()
        await asyncio.sleep(0)
asyncio.run(main())
