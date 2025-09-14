from __future__ import annotations
import random as r
from itertools import combinations
from abc import ABC, abstractmethod


class Card():
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.isShowing = False
    
    def faceUp(self):
        self.isShowing = True
    
    def __str__(self):
        if self.isShowing:
            if self.suit == 's':
               return self.rank + " of spades"
            if self.suit == 'c':
               return self.rank + " of clubs"
            if self.suit == 'd':
               return self.rank + " of diamonds"
            if self.suit == 'h':
               return self.rank + " of hearts"
        else:
            return "Face down"
    
    def get_card(self):
        return (self.suit, self.rank)

class Deck():
    SUITS = ('s','c','d','h')
    RANKS = ('2','3','4','5','6','7','8','9','10','J','Q','K','A')

    def __init__(self):
        self.full_deck = [Card(suit, rank) for suit in self.SUITS for rank in self.RANKS]
    
    def __str__(self):
        cards = []
        for card in self.full_deck:
            card.faceUp()
            cards.append(str(card))
        return ", ".join(cards)
    
    def shuffle(self):
        r.shuffle(self.full_deck)

    def deal(self):
        return self.full_deck.pop()
    
class Hand():
    def __init__(self):
        self.cards = []

    def add_card(self, card: Card):
        self.cards.append(card)
    
    def get_cards(self):
        # hand = [(card.suit, card.rank) if card.isShowing else tuple() for card in self.cards]
        hand = [card.get_card() for card in self.cards]
        return hand

    def get_card_objects(self):
        return self.cards

class Player():
    def __init__(self, name: str, hand: Hand, chips: int, button: bool =False):
        self.name = name
        self.hand = hand
        self.chips = chips
        self.button = button
        self.round = 0
        self.bet = 0
    
    def getName(self):
        return self.name

    def getChips(self):
        return self.chips
    
    def getHand(self):
        return self.hand.get_cards()
    
    def add_card(self, card):
        return self.hand.add_card(card)
    
    def getRound(self):
        return self.round
    
class Community():
    def __init__(self):
        self.cards = []

class State(ABC): # This is an abstract base class that serves as a model or something for the concrete states/classes that'll be implemented.
    @property
    def context(self) -> PokerGame:
        return self._context
    
    @context.setter
    def context(self, context: PokerGame) -> None:
        self._context = context
    
    @abstractmethod
    def placeBets(self) -> None:
        pass

# The Context class is the poker game.
class PokerGame():
    _state = None

    def __init__(self, number_of_players, state: State):
        self.setState(state)
        self.n_players = number_of_players
        self.deck = Deck()
        self.deck.shuffle()
        self.game = generatePlayerObjects(self.n_players, self.deck)
        self.chips = {player:[2000] for player in self.game.keys() if player != 'Community'}
        self.pot = [0]
        self.players = [player for player in self.game.keys() if player != 'Community']
        self.turn = 0
        self.user = 'P0'
        self.small_blind = 2
        self.big_blind = 5
        self.bet = self.big_blind
        self.player_small_blind = ''
        self.player_big_blind = ''
        self.button = 0
        self.Raise = 0
        self.raise_player = ''
        self.round = 0

    def setState(self, state: State):
        print(f"Context: Transitioning to {type(state).__name__}")
        self._state = state
        self._state.context = self
    
    def placeBets(self):
        self._state.placeBets()

"""My first concrete state. The initial round of betting.
1. The player should only be able to see his/her own hand and three community cards.
2. Two players give the big blind and the small blind. This rotates after the completion of every hand.
3. Players have the option of calling the big blind, raising, or folding.
    - If a player folds, they should be deleted from the player dictionary.
    - If a player raises, everyone, including the player who posted the big blind, must call, raise again, or fold.
    - Betting continues until all players have called or all players but one have folded.
    - If all players but one have folded, the whole round is over."""

class PreFlop(State):
    def placeBets(self):
        commands = ["bet", "raise", "call", "fold"]
        called = set()
        folded = set()
        print(f"{self.context.players=}")
        while len(called) + len(folded) < len(self.context.players) and len(folded) < len(self.context.players) - 1:
            command = ''
            player = self.context.players[self.context.turn % len(self.context.players)]
            print("It's", player + "'s turn")

            if player in folded:
                print(f"Player {player} folded.")
                continue

            if self.context.turn == 1:
                self.context.player_big_blind = player
                self.context.chips[player][0] -= self.context.big_blind
                self.context.pot[0] += self.context.big_blind
                called.add(player)
                self.context.turn += 1
                print(f"{player} posted big blind.")
                print(f"Pot: {self.context.pot[0]}")
                print(f"Turn: {self.context.turn}")
                continue

            if self.context.turn == 0:
                self.context.player_small_blind = player
                self.context.chips[player][0] -= self.context.small_blind
                self.context.pot[0] += self.context.small_blind
                self.context.turn += 1
                print(f"{player} posted small blind.")
                print(f"Pot: {self.context.pot[0]}")
                print(f"Turn: {self.context.turn}")
                continue

            # if player == self.user:
            while command.lower() not in commands:
                command = input("Call, raise, or fold: ").lower()
            
            if command == "call":
                if player == self.context.player_small_blind and self.context.turn == self.context.players.index(player) + len(self.context.players):
                    self.context.chips[player][0] -= (self.context.bet - self.context.small_blind)
                    self.context.pot[0] += (self.context.bet - self.context.small_blind)
                    print(f"{player} who posted small blind called.")
                    print(f"Pot: {self.context.pot[0]}")

                    if player not in called:
                        called.add(player)
                    self.context.turn += 1

                    if self.context.turn % len(self.context.players) == 0:
                        self.context.round += 1

                    print(f"Turn: {self.context.turn}")
                    continue
                #####*************FIGURE OUT RAISING
                # if player not in called and self.context.turn - raise_turn:
                #     self.context.chips[player][0] -= (self.context.bet - (self.context.bet - self.context.Raise * self.context.big_blind))
                self.context.pot[0] += self.context.bet
                self.context.turn += 1
                if self.context.turn % len(self.context.players) == 0:
                    self.context.round += 1
                print(f"{player} called.")
                print(f"Pot: {self.context.pot[0]}")
                print(f"Turn: {self.context.turn}")
                
                if player not in called:
                    called.add(player)
                print(f"{called=}")
                continue
            
            if command == "raise":
                # raise_turn = self.context.turn
                self.context.raise_player = player
                self.context.bet += 5
                self.context.chips[player][0] -= self.context.bet
                self.context.pot[0] += self.context.bet
                self.context.turn += 1
                if self.context.turn % len(self.context.players) == 0:
                    self.context.round += 1
                called = {player}
                print(f"{player} raised.")
                print(f"{called=}")
                print(f"Pot: {self.context.pot[0]}")
                print(f"Turn: {self.context.turn}")
                continue
            
            if command == "fold":
                folded.add(player)
                self.context.turn += 1
                print(f"{player} folded.")
                print(f"{folded=}")
                print(f"Pot: {self.context.pot[0]}")
                print(f"Turn: {self.context.turn}")
                if self.context.turn % len(self.context.players) == 0:
                    self.context.round += 1
                continue
            
            print("Nothing happened for some reason.")
        self.context.button += 1
        self.context.setState(Flop())

class Flop(State):
    def placeBets(self):
        pass
        # return super().placeBets()

                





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
    # for i, card in enumerate(players["Community"].get_card_objects()):
    #     if i < 3:
    #         card.faceUp()
    return players

def generatePlayerObjects(n, game_deck):
    players = tuple(Player("P" + str(i), Hand(), 2000) if i != 0 else Player("P" + str(i), Hand(), 2000, True) for i in range(n))
    
    for player in players:
        for j in range(2):
            player.add_card(game_deck.deal())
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
    ace_to_ace_ranks = ("A",) + Deck.RANKS
    straights = tuple(zip(ace_to_ace_ranks, ace_to_ace_ranks[1:], ace_to_ace_ranks[2:], ace_to_ace_ranks[3:], ace_to_ace_ranks[4:]))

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

def rank_hand(player_cards=[('d','K'),('h','K')], common_cards=[('s','K'),('d','7'),('s','4'),('c','K'),('h','7')]):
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
        if len(best_hand) > 5:
            best_hand = best_hand[:5]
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

            if len(pairs) == 1:
                high_pair = pairs[0]
            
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
        kickers = sortCards([card for card in full_hand if card not in high_hand and card in player_cards], reverse=True)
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
        if len(high_hand) > 5:
            high_hand = high_hand[:5]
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
    # Nothing needs to be changed. The key list is left as is.

    # Again, for any straight flush, high_cards must be compared. If they're the same, it's a tie. No kickers are checked.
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
    
        # This is only necessary if the four-of-a-kind is community. Only the fifth card needs to be compared.
        if len(key_list) > 1:
            highest_fifth_rank = max(Deck.RANKS.index(same_type_hands[player][0][-1][1]) for player in same_type_hands.keys())
            highest_fifth_type = Deck.RANKS[highest_fifth_rank]
            second_round_picks = [player for player in same_type_hands.keys()
                                    if same_type_hands[player][0][-1][1] == highest_fifth_type]
            key_list = [player for player in key_list if player in second_round_picks]
        
    # Tie breaker for full house. The trios will never be tied unless they are in community. The pairs could be tied AND different.
    # If both the pair and trio are tied, kickers aren't considered.
    if same_type_hands[key_list[0]][-1] == "Full House":
        high_card_rank = max(Deck.RANKS.index(same_type_hands[player][1]) for player in same_type_hands.keys())
        high_card = Deck.RANKS[high_card_rank]
        first_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][1] == high_card]
        key_list = [player for player in key_list if player in first_round_picks]

        if len(key_list) > 1:
            highest_rank_pair = max(Deck.RANKS.index(same_type_hands[player][0][-1][1]) for player in same_type_hands.keys()
                                    if player in first_round_picks)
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
        # 4) The key list is modified by the loop on the go.
        
        flag = False
        highest_ranked_cards = []
        for i in range(5):
            if flag == True:
                break
            max_rank = max(Deck.RANKS.index(card[1])
                           for player in same_type_hands.keys() 
                           for card in same_type_hands[player][0]
                           if card[1] not in highest_ranked_cards and player in key_list)
            current_high_card = Deck.RANKS[max_rank]
            for player in key_list:
                if same_type_hands[player][0][i][1] != current_high_card:
                    del key_list[key_list.index(player)]
                if len(key_list) == 1:
                    flag = True
                    break
            highest_ranked_cards.append(Deck.RANKS[max_rank])
    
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
    
        # Borrow the same technique from flushes to compare only the last two cards. It deletes losing players from the key list.
        if len(key_list) > 1:
            flag = False
            highest_ranked_cards = []
            for i in range(3, 5):
                if flag == True:
                    break
                max_rank = max(Deck.RANKS.index(card[1])
                            for player in same_type_hands.keys() 
                            for j, card in enumerate(same_type_hands[player][0])
                            if card[1] not in highest_ranked_cards and j > 2 and player in key_list)
                current_high_card = Deck.RANKS[max_rank]
                for player in key_list:
                    if same_type_hands[player][0][i][1] != current_high_card:
                        del key_list[key_list.index(player)]
                    if len(key_list) == 1:
                        flag = True
                        break
                highest_ranked_cards.append(Deck.RANKS[max_rank])

    # Highest ranked pair wins. If they're the same, second highest pair wins. If they're also the same, highest kicker wins.
    # If they're the same, it's a tie.
    if same_type_hands[key_list[0]][-1] == "Two Pair":
        highest_rank_pair = max(Deck.RANKS.index(same_type_hands[player][1]) for player in same_type_hands.keys())
        highest_pair_type = Deck.RANKS[highest_rank_pair]
        first_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][0][0][1] == highest_pair_type]
        key_list = [player for player in same_type_hands.keys() if player in first_round_picks]

        if len(key_list) > 1:
            second_highest_rank_pair = max(Deck.RANKS.index(same_type_hands[player][0][2][1])
                                           for player in same_type_hands.keys() if player in key_list)
            second_highest_pair_type = Deck.RANKS[second_highest_rank_pair]
            second_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][0][2][1] == second_highest_pair_type]
            key_list = [player for player in same_type_hands.keys() if player in second_round_picks]

        if len(key_list) > 1:
            highest_rank_kicker = max(Deck.RANKS.index(same_type_hands[player][0][-1][1])
                                      for player in same_type_hands.keys() if player in key_list)
            highest_kicker_type = Deck.RANKS[highest_rank_kicker]
            third_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][0][-1][1] == highest_kicker_type]
            key_list = [player for player in same_type_hands.keys() if player in third_round_picks]
    
    # Highest ranked pair wins. If they're the same, highest kicker wins. Go down the line for each kicker using technique from flushes.
    # If they're the same, it's a tie. Check high cards first.
    if same_type_hands[key_list[0]][-1] == "One Pair":
        highest_pair_rank = max(Deck.RANKS.index(same_type_hands[player][1]) for player in same_type_hands.keys())
        highest_pair_type = Deck.RANKS[highest_pair_rank]
        first_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][0][0][1] == highest_pair_type]
        key_list = [player for player in same_type_hands.keys() if player in first_round_picks]

        if len(key_list) > 1:
            highest_ranked_cards = []
            flag = False
            for i in range(2, 5):
                if flag == True:
                    break
                max_rank = max(Deck.RANKS.index(card[1])
                            for player in same_type_hands.keys() 
                            for j, card in enumerate(same_type_hands[player][0])
                            if card[1] not in highest_ranked_cards and j > 1 and player in key_list)
                current_high_card = Deck.RANKS[max_rank]
                for player in key_list:
                    if same_type_hands[player][0][i][1] != current_high_card:
                        del key_list[key_list.index(player)]
                    if len(key_list) == 1:
                        flag = True
                        break
                highest_ranked_cards.append(Deck.RANKS[max_rank])
    
    # Highest card wins. If high card is the same, compare only the other card.
    if same_type_hands[key_list[0]][-1] == "High Card":
        highest_card_rank = max(Deck.RANKS.index(same_type_hands[player][1]) for player in same_type_hands.keys())
        highest_card_type = Deck.RANKS[highest_card_rank]

        first_round_picks = first_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][0][0][1] == highest_card_type]
        key_list = [player for player in same_type_hands.keys() if player in first_round_picks]

        if len(key_list) > 1:
            second_highest_card_rank = max(Deck.RANKS.index(same_type_hands[player][0][1][1])
                                           for player in same_type_hands.keys() if player in key_list)
            second_highest_card_type = Deck.RANKS[second_highest_card_rank]
            second_round_picks = [player for player in same_type_hands.keys() if same_type_hands[player][0][1][1] == second_highest_card_type]
            key_list = [player for player in same_type_hands.keys() if player in second_round_picks]

    final_winners = [(player, same_type_hands[player]) for player in same_type_hands.keys() if player in key_list]

    return final_winners

def chooseWinner(players):
    global hand_ranks
    hand_ranks = ("High Card", "One Pair", "Two Pair", "Three-of-a-Kind", "Straight", "Flush", "Full House", "Four-of-a-Kind", "Straight Flush", "ROYAL STRAIGHT FLUSH")
    player_ranks = dict()
    for key in players.keys():
        # try:
        ranking = hand_ranks.index(rank_hand(players[key].get_cards(), players['Community'].get_cards())[-1])
        player_ranks[key] = ranking
        # except ValueError:
        #     print("Exception")
        #     print(f"{rank_hand(players[key].get_cards(), players['Community'].get_cards())[-1]=}")
    
    highest_rank = max(player_ranks[key] for key in player_ranks.keys() if key != 'Community')
    highest_rank_players = [(key, rank_hand(players[key].get_cards(), players['Community'].get_cards()))
                            for key in player_ranks.keys() if player_ranks[key] == highest_rank and key != 'Community']
    highest_rank_hands = {player:results for player, results in highest_rank_players}

    test_hands = {'P0':((('c', 'Q'), ('c', 'Q'), ('s', 'J'), ('s', 'J'), ('d', '8')), 'Q', 'Two Pair'), 'P1':((('c', 'Q'), ('c', 'Q'), ('s', 'J'), ('s', 'J'), ('d', '8')), 'Q', 'Two Pair'), 'P2':((('c', 'Q'), ('c', 'Q'), ('s', 'J'), ('s', 'J'), ('d', '8')), 'Q', 'Two Pair'), 'P3':((('c', 'Q'), ('c', 'Q'), ('s', 'J'), ('s', 'J'), ('d', '8')), 'Q', 'Two Pair')}
    
    if len(highest_rank_hands) > 1:
    #    print("TIE REACHED")
    #    print(highest_rank_hands)
       return breakTie(highest_rank_hands)
    
    winning_players = [(player, highest_rank_hands[player]) for player in highest_rank_hands.keys()]
    return winning_players

poker_game = PokerGame(4, PreFlop())
poker_game.placeBets()
poker_game_objects = PokerGame(4, PreFlop())

# deck = Deck()
# deck.shuffle()
# game = generatePlayers(4, deck)
# winners = chooseWinner(game)
# print(winners)

# for player in game.keys():
#     print(list(str(card) for card in game[player].get_cards()))
