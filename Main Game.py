import random as r
import numpy as np
from itertools import combinations

class Deck():
    SUITS = ('s','c','d','h')
    RANKS = ('2','3','4','5','6','7','8','9','10','J','Q','K','A')
    def __init__(self):
        self.cards = []
        self.build()
    
    def __str__(self):
        deck = []
        for rank, suit in self.cards:
            deck.append(rank + suit)
        return ' '.join(deck)
    
    def build(self):
        for rank in Deck.RANKS:
            for suit in Deck.SUITS:
                self.cards.append((suit, rank))
    
    def shuffle(self):
        r.shuffle(self.cards)
    
    def deal(self):
        if len(self.cards) > 1:
            return self.cards.pop()
        
class Hand(Deck):
    def __init__(self):
        self.cards = []
        self.value = 0
    
    def __str__(self):
        h = []
        for rank, suit in self.cards:
            h.append(rank + suit)
        return ' '.join(h)

    def add_card(self, card):
        self.cards.append(card)

    def get_cards(self):
        return self.cards

    # def rank_hand(self):
    #     # Check for straight flush
    #     full_hand = self.cards + players['Community'].get_cards()

def generatePlayers(n, game_deck):
    players = dict()

    for i in range(n):
        player_name = 'P' + str(i)
        players[player_name] = Hand()

        for j in range(2):
            players[player_name].add_card(game_deck.deal())

    players['Community'] = Hand()
    for k in range(5):
        players['Community'].add_card(game_deck.deal())
    
    return players

def sortCards(set_of_cards=[], reverse=False):
    if reverse == False:
        while any(Deck.RANKS.index(set_of_cards[i][1]) > Deck.RANKS.index(set_of_cards[i+1][1]) for i in range(len(set_of_cards) - 1)):
            for i in range(len(set_of_cards) - 1):
                if Deck.RANKS.index(set_of_cards[i][1]) > Deck.RANKS.index(set_of_cards[i+1][1]):
                    set_of_cards[i], set_of_cards[i+1] = set_of_cards[i+1], set_of_cards[i]
    else:
        while any(Deck.RANKS.index(set_of_cards[i][1]) < Deck.RANKS.index(set_of_cards[i+1][1]) for i in range(len(set_of_cards) - 1)):
            for i in range(len(set_of_cards) - 1):
                if Deck.RANKS.index(set_of_cards[i][1]) < Deck.RANKS.index(set_of_cards[i+1][1]):
                    set_of_cards[i], set_of_cards[i+1] = set_of_cards[i+1], set_of_cards[i]
    return set_of_cards

def isFlush(five_card_combo=[('c','5'),('c','10'),('c','J'),('c','4'),('c','7')]):
    if all(five_card_combo[i][0] == five_card_combo[0][0] for i in range(5)):
        return True
    return False

def isStraight(five_card_combo=[('c','5'),('c','6'),('c','8'),('c','9'),('c','7')]):
    if any(five_card_combo[i][1] == five_card_combo[j][1] for i in range(5) for j in range(5) if i != j):
        return False

    for straight in straights:
        if all(five_card_combo[i][1] in straight for i in range(5)):
            return True
    return False

def isQuad(four_card_combo):
    if all(four_card_combo[i][1] == four_card_combo[0][1] for i in range(4)):
        return True
    return False

def isTrio(three_card_combo):
    if all(three_card_combo[i][1] == three_card_combo[0][1] for i in range(3)):
        return True
    return False

def isPair(two_card_combo):
    if two_card_combo[0][1] == two_card_combo[1][1]:
        return True
    return False

def rank_hand(player_cards=[('d','3'),('h','K')], common_cards=[('s','5'),('d','4'),('s','A'),('c','7'),('h','8')]):
    full_hand = player_cards + common_cards

    # Check for the presence of straight flushes
    straight_flushes = []
    for hand in combinations(full_hand, 5):
        if isFlush(hand) and isStraight(hand):
            straight_flushes.append(hand)

    # Next two if statements are skipped if there are no straight flushes
    if len(straight_flushes) == 1:
        if any(straight_flushes[0][c][1] == 'A' for c in range(5)) and any(straight_flushes[0][c][1] == '2' for c in range(5)):
            high_card = '5'
            high_hand = straight_flushes[0]
            kickers = sortCards([card for card in player_cards if card not in high_hand], reverse=True)
            return (high_hand, high_card, 'Straight Flush')
        
        high_hand = straight_flushes[0]
        high_card = Deck.RANKS[max(Deck.RANKS.index(straight_flushes[0][c][1]) for c in range(5))]
        kickers = sortCards([card for card in player_cards if card not in high_hand], reverse=True)
        if high_card == 'A':
            return (high_hand, high_card, 'ROYAL STRAIGHT FLUSH')
        else:
            return (high_hand, high_card, 'Straight Flush')
    
    # This if statement finds the highest ranked straight flush
    if len(straight_flushes) > 1:

        # If more than one straight flush is present, the lowest straight flush is clearly not the highest one. Therefore, it can be
        # immediately deleted.
        for i, straight_flush in enumerate(straight_flushes):
            if any(straight_flush[c][1] == 'A' for h in range(len(straight_flushes)) for c in range(5)) \
                and any(straight_flush[c][1] == '2' for h in range(len(straight_flushes)) for c in range(5)):
                del straight_flushes[i]
        
        highest_rank = 0
        for straight_flush in straight_flushes:
            # print(straight_flush)
            if max(Deck.RANKS.index(straight_flushes[h][c][1]) for h in range(len(straight_flushes)) for c in range(5)) > highest_rank:
                highest_rank = max(Deck.RANKS.index(straight_flushes[h][c][1]) for h in range(len(straight_flushes)) for c in range(5))
                ###CHECK ON THIS### <- Don't remember what I was supposed to check. Need to do better with notes like this next time.
                high_hand = straight_flush
                high_card = Deck.RANKS[highest_rank]
                kickers = sortCards([card for card in player_cards if card not in high_hand], reverse=True)
        if high_card == 'A':
            return (high_hand, high_card, 'ROYAL STRAIGHT FLUSH')
        else:
            return (high_hand, high_card, 'Straight Flush')
    
    # Check for four-of-a-kind. It's only possible for a given player to have one of these hands because they have
    # 7 cards to make a hand from. Two of these would equal 8 cards
    quad = []
    for hand in combinations(full_hand, 4):
        if isQuad(hand):
            quad.append(hand)
    if len(quad) == 1:
        best_fifth_card = tuple([card for card in full_hand 
                           if Deck.RANKS.index(card[1]) == max(Deck.RANKS.index(full_hand[i][1]) for i in range(len(full_hand))
                                                               if full_hand[i] not in quad[0])])
        best_hand = quad[0] + best_fifth_card
        return (best_hand, hand[0][1], 'Four-of-a-Kind')
    
    # Check for full house. It's not possible for players to have the same trio unless those are community cards
    # because there are only 4 suits. Highest ranked trio wins. Otherwise, the highest ranked pair wins. If the pairs are tied, 
    # they split the pot. If the full house is community, high card wins.
    trio_checklist = {trio for trio in combinations(full_hand, 3) if isTrio(trio)}
    pair_checklist = {pair for pair in combinations(full_hand, 2) if isPair(pair)}
    full_house_set = trio_checklist ^ pair_checklist

    if len(full_house_set) > 4:
        trios = []
        for trio in combinations(full_hand, 3):
            if isTrio(trio):
                trios.append(trio)
        
        if len(trios) == 2:
            highest_rank = max(Deck.RANKS.index(trios[h][0][1]) for h in range(2))
            for trio in trios:
                if Deck.RANKS.index(trio[0][1]) == highest_rank:
                    high_trio = trio
                    high_card_trio = trio[0][1]

            for pair in combinations(full_hand, 2):
                if isPair(pair) and pair[0] not in high_trio:
                    high_card_pair = pair[0][1]
                    kickers = sortCards([card for card in player_cards if card not in high_hand], reverse=True)
                    high_hand = high_trio + pair
                    return (high_hand, high_card_trio, "Full House")
            
        if len(trios) == 1:
            high_trio = trios[0]
            high_card_trio = high_trio[0][1]
            pairs = []
            for pair in combinations(full_hand, 2):
                if isPair(pair) and pair[0] not in high_trio:
                    pairs.append(pair)

            # Pick out the highest pair if there are two.
            if len(pairs) == 2:
                highest_rank = max(Deck.RANKS.index(pairs[h][0][1]) for h in range(2))
                for pair in pairs:
                    if Deck.RANKS.index(pair[0][1]) == highest_rank:
                        high_pair = pair
                        high_card_pair = pair[0][1]
                    high_card_pair = pair[0][1]

            if len(pairs) == 1:
                high_pair = pairs[0]
                high_card_pair = high_pair[0][1]
            
            high_hand = high_trio + high_pair

            kickers = sortCards([card for card in player_cards if card not in high_hand], reverse=True)
            return (high_hand, high_card_trio, "Full House")
    
    # Check for flushes
    flushes = []
    for hand in combinations(full_hand, 5):
        if isFlush(hand):
            flushes.append(hand)
    
    if len(flushes) > 0:
        highest_rank = max(Deck.RANKS.index(full_hand[c][1]) for c in range(len(full_hand)) if full_hand[c][0] == flushes[0][0][0])
        flush_suit_cards = [card for card in full_hand if card[0] == flushes[0][0][0]]
        high_hand = sortCards(flush_suit_cards, reverse=True)[:5]
        high_card = Deck.RANKS[highest_rank]
        kickers = sortCards([card for card in player_cards if card not in high_hand], reverse=True)
        return (tuple(high_hand), high_card, "Flush")
    
    # Check for straights
    straights = []
    for hand in combinations(full_hand, 5):
        if isStraight(hand):
            straights.append(hand)
    
    if len(straights) == 1:
        if any(straights[0][c][1] == 'A' for c in range(5)) and any(straights[0][c][1] == '2' for c in range(5)):
            high_card = '5'
            high_hand = straights[0]
            kickers = sortCards([card for card in player_cards if card not in high_hand], reverse=True)
            return (high_hand, high_card, 'Straight')
        
        high_hand = straights[0]
        high_card = Deck.RANKS[max(Deck.RANKS.index(high_hand[c][1]) for c in range(5))]
        kickers = sortCards([card for card in player_cards if card not in high_hand], reverse=True)
        return (high_hand, high_card, 'Straight')
    
    # This if statement finds the highest ranked straight
    if len(straights) > 1:

        # If more than one straight is present, the lowest straight (five-high, ace on bottom) is clearly not the highest one. Therefore, it can be
        # immediately deleted.
        for i, straight in enumerate(straights):
            if any(straight[c][1] == 'A' for h in range(len(straights)) for c in range(5)) \
                and any(straight[c][1] == '2' for h in range(len(straights)) for c in range(5)):
                del straights[i]
        
        highest_rank = 0
        for straight in straights:
            if max(Deck.RANKS.index(straights[h][c][1]) for h in range(len(straights)) for c in range(5)) > highest_rank:
                highest_rank = max(Deck.RANKS.index(straights[h][c][1]) for h in range(len(straights)) for c in range(5))
            high_hand = straight
            high_card = Deck.RANKS[highest_rank]
        kickers = sortCards([card[1] for card in full_hand if card not in high_hand and card in player_cards], reverse=True)
        return (high_hand, high_card, 'Straight')
    
    # Check for three-of-a-kind
    trios = []
    for hand in combinations(full_hand, 3):
        if isTrio(hand):
            trios.append(hand)

    if len(trios) == 1:
        high_hand = trios[0]
        highest_rank = Deck.RANKS.index(high_hand[0][1])
        high_card = Deck.RANKS[highest_rank]
        for i in range(2):
            kickers = tuple([card for card in full_hand
                            if Deck.RANKS.index(card[1]) == max(Deck.RANKS.index(full_hand[i][1])
                                                                for i in range(len(full_hand))
                                                                if full_hand[i] not in high_hand)])
            high_hand += kickers
        return (high_hand, high_card, "Three-of-a-Kind")

    # Check for two pair
    pairs = [pair for pair in combinations(full_hand, 2) if isPair(pair)]

    # Find highest ranked pairs
    if len(pairs) > 1:
        all_cards = sortCards([card for pair in pairs for card in pair], reverse=True)
        high_hand = tuple([card for i, card in enumerate(all_cards) if i < 4])
        highest_rank = Deck.RANKS.index(high_hand[0][1])
        high_card = Deck.RANKS[highest_rank]
        kicker = tuple([card for card in full_hand
                        if Deck.RANKS.index(card[1]) == max(Deck.RANKS.index(full_hand[i][1])
                                                            for i in range(len(full_hand))
                                                            if full_hand[i] not in high_hand)])
        high_hand += kicker
        return (high_hand, high_card, "Two Pair")
        
    # Pairs have already been checked. This executes if only one pair is present.
    if len(pairs) == 1:
        high_hand = tuple(pairs[0])
        high_card = high_hand[0][1]
        for i in range(3):
            kickers = tuple([card for card in full_hand
                            if Deck.RANKS.index(card[1]) == max(Deck.RANKS.index(full_hand[i][1])
                                                                for i in range(len(full_hand))
                                                                if full_hand[i] not in high_hand)])
            high_hand += kickers
        return (high_hand, high_card, "One Pair")
    
    # If no other hands are present, then the only cards that matter are in the players' hands.
    highest_rank = max(Deck.RANKS.index(player_cards[i][1]) for i in range(2))
    high_hand = tuple([card for card in player_cards if card[1] == Deck.RANKS[highest_rank]])
    high_card = high_hand[0][1]
    kicker = tuple([card for card in player_cards if card[1] != high_card][0])
    return (tuple(sortCards(player_cards, reverse=True)), high_card, "High Card")

def breakTie(same_type_hands):

    # *** ALL FIVE CARD HANDS MUST BE REDONE *** If a five-card hand ties, that's it. No kickers are checked.
    key_list = list(same_type_hands.keys())

    # If players tie on a royal straight flush, that's only possible if all five cards are community.
    # Both kickers may need to be checked
    if same_type_hands[key_list[0]][-1] == "ROYAL STRAIGHT FLUSH":
        highest_rank = max(Deck.RANKS.index(same_type_hands[player][2][i][1]) for player in same_type_hands.keys() for i in range(len(same_type_hands[player][2])))
        highest_kicker = Deck.RANKS[highest_rank]
        
        first_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][2][0][1] == highest_kicker]
        key_list = [player for player in key_list if player in first_round_picks]

    # Again, for any straight flush, the only way to tie is if all cards are community cards, but first, high_cards must be compared.
    if same_type_hands[key_list[0]][-1] == "Straight Flush":
        high_card_rank = max(Deck.RANKS.index(same_type_hands[player][1]) for player in same_type_hands.keys())
        high_card = Deck.RANKS[high_card_rank]
        first_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][1] == high_card]
        key_list = [player for player in key_list if player in first_round_picks]

    # Four-of-a-kinds only tie if all four cards are in community. Otherwise, they can be ranked by the high card.
    if same_type_hands[key_list[0]][-1] == "Four-of-a-Kind":
        high_card_rank = max(Deck.RANKS.index(same_type_hands[player][1]) for player in same_type_hands.keys())
        high_card = Deck.RANKS[high_card_rank]
        first_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][1] == high_card]
        key_list = [player for player in key_list if player in first_round_picks]
    
        # This is only necessary if the four-of-a-kind is community Only the fifth card needs to be compared.
        if len(key_list) > 1:
            highest_rank = max(Deck.RANKS.index(same_type_hands[player][2][i][1]) for player in same_type_hands.keys() 
                                for i in range(len(same_type_hands[player][2])) if player in first_round_picks)
            highest_kicker = Deck.RANKS[highest_rank]
            
            second_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][2][0][1] == highest_kicker]
            key_list = [player for player in key_list if player in second_round_picks]

        # if len(key_list) > 1:
        #     third_highest_rank = max(Deck.RANKS.index(same_type_hands[player][2][i][1]) for player in same_type_hands.keys() for i in range(len(same_type_hands[player][2])) 
        #                             if Deck.RANKS.index(same_type_hands[player][2][i][1]) != highest_rank and player in second_round_picks)
        #     second_highest_kicker = Deck.RANKS[third_highest_rank]

        #     third_round_picks = [player for player in first_round_picks if same_type_hands[player][2][1][1] == second_highest_kicker]
        #     key_list = [player for player in key_list if player in third_round_picks]
    
    # Tie breaker for full house. The trios will never be tied unless they are in community. The pairs could be tied AND different.
    # If both the pair and trio are tied, kickers aren't considered.
    if same_type_hands[key_list[0]][-1] == "Full House":
        high_card_rank = max(Deck.RANKS.index(same_type_hands[player][1]) for player in same_type_hands.keys())
        high_card = Deck.RANKS[high_card_rank]
        first_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][1] == high_card]
        key_list = [player for player in key_list if player in first_round_picks]

        if len(key_list) > 1:
            highest_rank_pair = max(Deck.RANKS.index(same_type_hands[player][2][i][1]) for player in same_type_hands.keys() 
                                for i in range(len(same_type_hands[player][2])) if player in first_round_picks)
            highest_pair_card = Deck.RANKS[highest_rank_pair]
            
            second_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][0][-1][1] == highest_pair_card]
            key_list = [player for player in key_list if player in second_round_picks]

    # Tie breaker for flush. Highest card wins. If that's tied, each card is checked in turn until the highest card is found. If the highest
    # flush is community, use two kicker cards. If there are fewer than two kicker cards, it's impossible to have a tie.
    
    if same_type_hands[key_list[0]][-1] == "Flush":

        # Eliminate untied flushes first. Flushes should already be sorted in descending order.
        # ***STRAT*** - 1) find the five highest ranking cards in descending order and put them in a list or tuple.
        # 2) Make a loop - if the ith card in a player's hand doesn't match the highest ranked ith card, put it in the loser's list.
        # 3) Collect labels and hands of players that are tied.
        # 4) Run the kicker routine as before.
        
        highest_ranked_cards = []
        for i in range(5):
            max_rank = max(Deck.RANKS.index(card[1])
                           for player in same_type_hands.keys() 
                           for card in same_type_hands[player][0]
                           if card[1] not in highest_ranked_cards and player in key_list)
            current_high_card = Deck.RANKS[max_rank]
            for player in key_list:
                if same_type_hands[player][0][i][1] != current_high_card:
                    del key_list[key_list.index(player)]
            highest_ranked_cards.append(Deck.RANKS[max_rank])
        
        first_round_picks = [player for player in key_list]

        if len(key_list) > 1:
            highest_rank = max(Deck.RANKS.index(same_type_hands[player][2][i][1]) for player in same_type_hands.keys() 
                                for i in range(len(same_type_hands[player][2])) if player in first_round_picks)
            highest_kicker = Deck.RANKS[highest_rank]
            
            second_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][2][0][1] == highest_kicker]
            key_list = [player for player in key_list if player in second_round_picks]

        if len(key_list) > 1:
            third_highest_rank = max(Deck.RANKS.index(same_type_hands[player][2][i][1]) for player in same_type_hands.keys() for i in range(len(same_type_hands[player][2])) 
                                    if Deck.RANKS.index(same_type_hands[player][2][i][1]) != highest_rank and player in second_round_picks)
            second_highest_kicker = Deck.RANKS[third_highest_rank]

            third_round_picks = [player for player in first_round_picks if same_type_hands[player][2][1][1] == second_highest_kicker]
            key_list = [player for player in key_list if player in third_round_picks]
    
    # For straights, the highest card wins. No kickers are considered in the case of a tie.
    if same_type_hands[key_list[0]][-1] == "Straight":
        high_card_rank = max(Deck.RANKS.index(same_type_hands[player][1]) for player in same_type_hands.keys())
        high_card = Deck.RANKS[high_card_rank]
        first_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][1] == high_card]
        key_list = [player for player in key_list if player in first_round_picks]
    
    if same_type_hands[key_list[0]][-1] == "Three-of-a-Kind":
        high_card_rank = max(Deck.RANKS.index(same_type_hands[player][1]) for player in same_type_hands.keys())
        high_card = Deck.RANKS[high_card_rank]
        first_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][1] == high_card]
        key_list = [player for player in key_list if player in first_round_picks]

        # NOW kickers may be relevant. Construct the best five-card hand for each player. Rewrite rank_hand to return the best five-card hand
        # regardless of type.


    final_winners = [(player, same_type_hands[player]) for player in same_type_hands.keys() if player in key_list]

    return final_winners

def chooseWinner(players):
    hand_ranks = ("High Card", "One Pair", "Two Pair", "Three-of-a-Kind", "Straight", "Flush", "Full House", "Four-of-a-Kind", "Straight Flush", "ROYAL STRAIGHT FLUSH")
    player_ranks = dict()
    for key in players.keys():
        try:
            ranking = hand_ranks.index(rank_hand(players[key].get_cards(), players['Community'].get_cards())[-1])
            player_ranks[key] = ranking
        except ValueError:
            print("Exception")
            print(f"{rank_hand(players[key].get_cards(), players['Community'].get_cards())[-1]=}")
    
    winning_rank = max(player_ranks[key] for key in player_ranks.keys() if key != 'Community')
    winning_players = [(key, rank_hand(players[key].get_cards(), players['Community'].get_cards()))
                       for key in player_ranks.keys() if player_ranks[key] == winning_rank and key != 'Community']
    winning_hands = {player:result for player, result in winning_players}

    test_hands = {'P2':((('s', 'K'), ('c', 'Q'), ('d', 'J'), ('h', '10'), ('d','9')), 'K', [('s', '10'),('c','7')], 'Straight'), 'P3':((('h', 'K'), ('d', 'Q'), ('c', 'J'), ('d', '10'), ('h','9')), 'K', [('h', '10'),('h','6')], 'Straight'), 'P0':((('d', 'Q'), ('s', 'J'), ('d', '10'), ('h', '9'), ('d','8')), 'Q', [('c', '9'),('s','8')], 'Straight')}
    if len(test_hands) > 1:
       return breakTie(test_hands)
    
    # if len(test_hands) == 1:
    #     final_winners = test_hands

    # if len(test_hands) > 1:
    #     print('REACHED TEST')
    #     for i, key in enumerate(test_hands.keys()):
    #         print(f"{test_hands[key]=}")
    #     try:
    #         highest_rank = max(Deck.RANKS.index(test_hands[key][1]) for key in test_hands.keys())
    #         highest_card = Deck.RANKS[highest_rank]
    #     except IndexError:
    #         print("Index error: x not in tuple:")
    #         print(f"{test_hands=}")
    #     except ValueError as e:
    #         print(e)
    #         print(f"{test_hands=}")

    #     for key in test_hands.keys():
    #     #     print(f"{test_hands[key][0]=}")
    #     #     print(f"{test_hands[key][1]=}")
    #     #     print(f"{test_hands[key][2]=}")
    #     #     print(f"{test_hands[key][3]=}")
    #     print(f"{highest_rank=}")
    #     print(f"{highest_card=}")
    #     hand_type = hand_ranks.index(winning_players[0][1][-1])
    #     highest_rank_kicker = max(Deck.RANKS.index(test_hands[player][2][i]) for player in test_hands for i in range(len(test_hands[player][2])))
    #     # highest_kicker = []
    #     # sorted_kicker_ranks = [c[1] for c in sortCards(list({card for player in test_hands.keys() for card in test_hands[player][2]}), reverse=True)]
    #     # highest_kicker_ranks = []
    #     # for rank in sorted_kicker_ranks:
    #     #     if rank not in highest_kicker_ranks:
    #     #         highest_kicker_ranks.append(rank)
        
    #     # if len(highest_kicker_ranks) > 1:
    #     #     highest_kicker_ranks = highest_kicker_ranks[:2]

    #     # print(f"{sorted_kicker_ranks=}")
    #     # print(f"{highest_kicker_ranks=}")

    #     # if hand_type > -1:
    #     #     count = len(highest_kicker_ranks)
        
    #     wins = set()
    #     losses = set()

    #     player_kickers_dict = {player:test_hands[player][2] for player in test_hands}
    #     for player in player_kickers_dict.keys():
    #         if Deck.RANKS.index(player_kickers_dict[player][0][1]) == highest_rank_kicker:
    #             wins.add(player)
        
    #     # if len(wins) == 1:
    #     #     final_winners = [(player, test_hands[players]) for player in test_hands.keys() if 
    #     # for i, player in enumerate(player_key_list):
    #     #     if Deck.RANKS.index()   
    #         # for i in range(i + 1, len(player_key_list)):
    #         #     if Deck.RANKS.index()
        
    #         # while count > 0:
                
    #             # for player in test_hands.keys():
    #                 # print(f"{test_hands[player][2]=}")
    #             #     if Deck.RANKS.index(test_hands[player][2][count][1]) == Deck.RANKS.index(sorted_kickers[count][1]):
    #             #         final_winners.append((player, test_hands[player]))
    #             #         count -= 1
    #             #         print(f"{count=}")
    #             #     print(f"{count=}")
    #             #     count -= 1
    #             # print(f"{count=}")

    #         # print('TIE BREAKER')
    #         # if all(len(player[1][2]) == 0 for player in winning_players):
    #         #     return winning_players

    #         # for player in winning_players:
    #         #     pass

    # return final_winners

all_possible_ranks = ('A',) + Deck.RANKS
straights = tuple(zip(all_possible_ranks, all_possible_ranks[1:], all_possible_ranks[2:], all_possible_ranks[3:], all_possible_ranks[4:]))


print(rank_hand())
# deck = Deck()
# deck.shuffle()

# # print(f"Deck: {deck}")

# game = generatePlayers(4, deck)

# # print(f"Deck: {deck}")

# winners = chooseWinner(game)
# print(f"The winning players are: {winners}")

# # for winner in winners:
# #     print(f"{winner[1][-1]}: {winner[1][0]}")
# # print(rank_hand())
