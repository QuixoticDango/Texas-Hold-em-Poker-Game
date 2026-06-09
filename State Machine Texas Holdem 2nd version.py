from __future__ import annotations
import random as r
from itertools import combinations
from abc import ABC, abstractmethod
import math as m

"""The entire full house method needs to be rewritten. It's working, but it's not doing it the way I thought it was. Finding the symmetric
difference between the pair and trio sets will always completely combine both lists. It's an unnecessary step."""

class Card():
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.isShowing = False
    
    def faceUp(self):
        self.isShowing = True
        return self
    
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
    
    def getCardCmd(self):
        return (self.suit, self.rank)
    
    def getCard(self):
        if self.isShowing:
            return (self.suit, self.rank)
        else:
            return ('', '')

class Deck():
    SUITS = ('d','h','c','s')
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
        return self

    def deal(self):
        return self.full_deck.pop()
    
    def getCards(self):
        cards = []
        for card in self.full_deck:
            cards.append(card.getCardCmd())
        return cards
    
class Hand():
    def __init__(self):
        self.cards = []

    def addCard(self, card: Card):
        self.cards.append(card)
        return self
    
    def getCards(self):
        # hand = [(card.suit, card.rank) if card.isShowing else tuple() for card in self.cards]
        hand = [card.getCardCmd() for card in self.cards]
        return hand

    def getCardObjects(self):
        return self.cards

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
    # Current_ante should reset when transitioning to the next round of betting.
    big_blind = 5
    small_blind = 2

    def __init__(self, number_of_players, state: State):
        self.setState(state)
        self.n_players = number_of_players
        self.deck = Deck()
        self.deck.shuffle()
        self.players = generatePlayers(self.n_players, self.deck)
        self.community = Hand()
        self.community = [self.community.addCard(self.deck.deal()) for i in range(5)][0]
        self.pot = [0]
        self.turn = 0
        self.user = 'P0'
        # self.small_blind = 2
        # self.big_blind = 5
        self.bet = self.big_blind
        self.player_small_blind = ''
        self.player_big_blind = ''
        self.button = 0
        self.fixed_raise = 5
        self.raise_player = ''
        self.round = 0

    @classmethod
    def setBlinds(cls):
        cls.big_blind = 0
        cls.small_blind = 0

        while cls.big_blind <= 0 or cls.big_blind <= cls.small_blind or type(cls.big_blind) != int \
        or type(cls.small.blind) != int:
            cls.small_blind = int(input("Value of the small blind: "))
            cls.big_blind = int(input("Value of the big blind: "))

    def setState(self, state: State):
        print(f"Context: Transitioning to {type(state).__name__}")
        self._state = state
        self._state.context = self
    
    def placeBets(self):
        self._state.placeBets()

class Player():
    def __init__(self, name: str, hand: Hand, chips: int):
        self.name = name
        self.hand = hand
        self.chips = chips
        self.current_round_bet = 0
        self.total_bet = 0
        self.hasButton = False
        self.folded = False
        self.isUser = False
    
    def __str__(self):
        return self.getName()

    def getName(self):
        return self.name

    def getChips(self):
        return self.chips
    
    def getHand(self):
        return self.hand.getCards()
    
    def getHandObj(self):
        return self.hand
    
    def addCard(self, card):
        return self.hand.addCard(card)

    def postBigBlind(self):
        self.total_bet += PokerGame.big_blind
        self.current_round_bet += PokerGame.big_blind
        self.chips -= PokerGame.big_blind
        return PokerGame.big_blind

    def postSmallBlind(self):
        self.total_bet += PokerGame.small_blind
        self.current_round_bet += PokerGame.small_blind
        self.chips -= PokerGame.small_blind
        return PokerGame.small_blind

    def anteUp(self, amount):
        self.total_bet += amount
        self.current_round_bet += amount
        self.chips -= amount

    def fold(self):
        self.folded = True
        return self
    
    def unfold(self):
        self.folded = False
        return self
    
    def takeButton(self):
        self.hasButton = True
        return self
    
    def passButton(self):
        self.hasButton = False
        return self
    
    def defineUser(self):
        self.isUser = True
        return self

"""My first concrete state. The initial round of betting.
1. The player should only be able to see his/her own hand and three community cards.
2. Two players give the big blind and the small blind. This rotates after the completion of every hand.
3. Players have the option of calling the big blind, raising, or folding.
    - If a player folds, they should be deleted from the player dictionary.
    - If a player raises, everyone, including the player who posted the big blind, must call, raise again, or fold.
    - Betting continues until all players have called or all players but one have folded.
    - If all players but one have folded, the whole round is over.
    
4. ALRIGHT. SO, for raising, every player must put the same amount into the pot. If someone raises, the amount every player who calls must put in is
now equal to the amount bet by the raiser in that round minus the amount already bet by the individual player for that round. When the round ends,
every players current_round_bet should be reset to 0, and their total bets should be equal UNLESS a player folded. Folded players should not be
considered here."""

"""Now I need to keep up with the probablility of getting a certain type of hand. This should change every time a new card appears."""

class PreFlop(State):
    def placeBets(self):
        commands = ["call", "raise", "fold"]
        called = set()
        players = self.context.players
        player_names = [player.getName() for player in players]
        pot = self.context.pot
        # Current max ante only increases in a round if someone raises
        current_max_ante = PokerGame.big_blind
        dealer = [player for player in players if player.hasButton == True][0]
        turn = players.index(dealer) + 1

        print(f"Current dealer: {dealer}")
        print(f"{player_names=}")
        print()

        while len(called) + sum(1 for player in players if player.folded) < len(players) \
            and sum(1 for player in players if player.folded) < len(players) - 1:

            command = ''
            player = players[turn % len(players)]
            print("It's", player.name + "'s turn")

            if player.folded:
                print(f"Player {player} folded.")
                turn += 1
                continue

            if turn == 2:
                pot[0] += player.postBigBlind()
                called.add(player)
                turn += 1

                print(f"{player} posted big blind.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print()
                continue

            if turn == 1:
                pot[0] += player.postSmallBlind()
                turn += 1

                print(f"{player} posted small blind.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print()
                continue

            # if player.isUser:
            print(player.getHand())
            print()

            while command.lower() not in commands:
                command = input("Call, raise, or fold: ").lower()
            
            if command == "call":
                if player not in called:
                    called.add(player)
                
                ante = current_max_ante - player.current_round_bet

                if ante == 0:
                    break

                player.anteUp(ante)
                pot[0] += ante
                turn += 1

                print(f"{player} called.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                # print(f"{called=}")
                print()
                continue
            
            if command == "raise":
                called = {player}
                current_max_ante += player.current_round_bet + self.context.fixed_raise
                
                ante = current_max_ante - player.current_round_bet
                
                player.anteUp(ante)
                pot[0] += ante
                turn += 1

                print(f"{player} raised.")
                print(f"{player} now has {player.getChips()} chips.")
                # print(f"{called=}")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print()
                continue
            
            if command == "fold":
                player.fold()
                turn += 1

                print(f"{player} folded.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print()
                continue
            
            print("Nothing happened for some reason.")

        if sum(1 for player in players if player.folded) == len(players) - 1:
            # The whole game should restart from the Pre-Flop state and all chips should be awarded to the player who didn't fold.
            # Pot should be reset to 0
            # self.context.setState(PreFlop())
            for player in players:
                if not player.folded:
                    winner = player
                    player.chips += pot[0]
            print("***RESULTS***")
            print()
            print(f"Pot: {self.context.pot[0]}")
            print()
            for player in players:
                if player == winner:
                    print(f"Winning players chip total: {winner}: {player.chips}")
                    print()
                else:
                    print(f"Remaining players: {player}: {player.chips}")
                    print()
            # Changing the state is unnecessary unless we advance to the next betting round.
            # All players must have their folded states reset.
            for player in players:
                player.unfold()
            for player in players:
                if player.hasButton:
                    button_holder = players.index(player)
                    new_button_holder = players[(button_holder + 1) % len(players)]
                    player.passButton()
                    break
            players[players.index(new_button_holder)].takeButton()
            pot[0] = 0

            for player in players:
                player.current_round_bet = 0

        else:
            # The next state should know who folded. Maybe I should make that a player attribute.
            # I need to set the current round bet for each player back to zero.
            for player in players:
                player.current_round_bet = 0

            self.context.setState(Flop())

class Flop(State):
    def placeBets(self):
        # Checking is now available, but only to the first person to start the round.
        # At this point, I should display the first three community cards.
        called = set()
        checked = set()
        players = self.context.players
        pot = self.context.pot
        # Current max ante only increases in a round if someone raises
        current_max_ante = PokerGame.big_blind
        dealer = [player for player in players if player.hasButton == True][0]
        turn = players.index(dealer) + 1
        bet_count = 0

        print(f"Current dealer: {dealer}")
        print()

        while len(called) + sum(1 for player in players if player.folded) < len(players) \
            and sum(1 for player in players if player.folded) < len(players) - 1 \
                and not all(player in checked for player in players) \
                    and len(checked) + sum(1 for player in players if player.folded) < len(players):

            command = ''
            player = players[turn % len(players)]
            print("It's", player.name + "'s turn")
            print()

            if player.folded:
                print(f"Player {player} folded.")
                print()
                turn += 1
                continue

            print("Community cards:", list(card.faceUp().getCard() if i < 3 else card.getCard()
                                               for i, card in enumerate(self.context.community.getCardObjects())))
            print()

            # if player.isUser:
            print(player.getHand())

            if bet_count == 0:
                commands = ["check", "bet", "fold"]
                while command not in commands:
                    command = input("Check, bet, or fold: ").lower()
            else:
                commands = ["call", "raise", "fold"]
                while command not in commands:
                    command = input("Call, raise, or fold: ").lower()
            
            if command == "bet":
                bet_count += 1
                checked = set()
                ante = PokerGame.big_blind
                if player not in called:
                    called.add(player)

                player.anteUp(ante)
                pot[0] += ante
                turn += 1

                print(f"{player} placed a bet.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                # print(f"{called=}")
                print()
                continue
            
            if command == "check":
                checked.add(player)
                turn += 1

                print(f"{player} checked.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print(f"{checked=}")
                print()
                continue
            
            if command == "call":
                if player not in called:
                    called.add(player)
                
                ante = current_max_ante - player.current_round_bet

                if ante == 0:
                    break

                player.anteUp(ante)
                pot[0] += ante
                turn += 1
                print(f"{player} called.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                # print(f"{called=}")
                print()
                continue
            
            if command == "raise":
                called = {player}
                current_max_ante += player.current_round_bet + self.context.fixed_raise
                
                ante = current_max_ante - player.current_round_bet
                
                player.anteUp(ante)
                pot[0] += ante
                turn += 1

                print(f"{player} raised.")
                print(f"{player} now has {player.getChips()} chips.")
                # print(f"{called=}")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print()
                continue
            
            if command == "fold":
                player.fold()
                turn += 1
                print(f"{player} folded.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print()
                continue
            
            print("Nothing happened for some reason.")

        if sum(1 for player in players if player.folded) == len(players) - 1:
            # The whole game should restart from the Pre-Flop state and all chips should be awarded to the player who didn't fold.
            # Pot should be reset to 0
            # self.context.setState(PreFlop())
            for player in players:
                if not player.folded:
                    winner = player
                    player.chips += pot[0]
            pot[0] = 0
            print("***RESULTS***")
            print(f"Pot: {self.context.pot[0]}")
            print()
            for player in players:
                if player == winner:
                    print(f"Winning players chip total: {winner}: {player.chips}")
                    print()
                else:
                    print(f"Remaining players: {player}: {player.chips}")
                    print()
            # Changing the state is unnecessary unless we advance to the next betting round.
            # All players must have their folded states reset.
            for player in players:
                player.unfold()
            for player in players:
                if player.hasButton:
                    button_holder = players.index(player)
                    new_button_holder = players[(button_holder + 1) % len(players)]
                    player.passButton()
            players[players.index(new_button_holder)].takeButton()

            for player in players:
                player.current_round_bet = 0
            
            self.context.setState(PreFlop())

        else:
            print("Made it to Turn")
            print()
            # The next state should know who folded. Maybe I should make that a player attribute.
            for player in players:
                player.current_round_bet = 0

            self.context.setState(Turn())

class Turn(State):
    # Same as Flop state with one extra card revealed
    def placeBets(self):
        # Checking is now available, but only to the first person to start the round.
        # At this point, I should display the first three community cards.
        commands = ["bet", "raise", "call", "check", "fold"]
        called = set()
        checked = set()
        players = self.context.players
        pot = self.context.pot
        # Current max ante only increases in a round if someone raises
        current_max_ante = PokerGame.big_blind
        dealer = [player for player in players if player.hasButton == True][0]
        turn = players.index(dealer) + 1
        # under_the_gun = players[(turn + 2) % len(players)]
        bet_count = 0
        print(f"Current dealer: {dealer}")
        print()

        while len(called) + sum(1 for player in players if player.folded) < len(players) \
            and sum(1 for player in players if player.folded) < len(players) - 1 \
                and not all(player in checked for player in players) \
                    and len(checked) + sum(1 for player in players if player.folded) < len(players):

            command = ''
            player = players[turn % len(players)]
            print("It's", player.name + "'s turn")
            print()
            
            if player.folded:
                print(f"Player {player} folded.")
                print()
                turn += 1
                continue
            
            print("Community cards:", list(card.faceUp().getCard() if i < 4 else card.getCard()
                                               for i, card in enumerate(self.context.community.getCardObjects())))
            print()

            # if player.isUser:
            print(player.getHand())

            if bet_count == 0:
                commands = ["check", "bet", "fold"]
                while command not in commands:
                    command = input("Check, bet, or fold: ").lower()
            else:
                commands = ["call", "raise", "fold"]
                while command not in commands:
                    command = input("Call, raise, or fold: ").lower()
            
            if command == "bet":
                bet_count += 1
                checked = set()
                ante = PokerGame.big_blind
                called.add(player)

                player.anteUp(ante)
                pot[0] += ante
                turn += 1

                print(f"{player} placed a bet.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                # print(f"{called=}")
                print()
                continue
            
            if command == "check":
                checked.add(player)
                turn += 1

                print(f"{player} checked.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print(f"{checked=}")
                print()
                continue
            
            if command == "call":
                if player not in called:
                    called.add(player)
                
                ante = current_max_ante - player.current_round_bet

                if ante == 0:
                    break

                player.anteUp(ante)
                pot[0] += ante
                turn += 1
                print(f"{player} called.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                # print(f"{called=}")
                print()
                continue
            
            if command == "raise":
                called = {player}
                current_max_ante += player.current_round_bet + self.context.fixed_raise
                
                ante = current_max_ante - player.current_round_bet
                
                player.anteUp(ante)
                pot[0] += ante
                turn += 1

                print(f"{player} raised.")
                print(f"{player} now has {player.getChips()} chips.")
                # print(f"{called=}")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print()
                continue
            
            if command == "fold":
                player.fold()
                turn += 1
                print(f"{player} folded.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print()
                continue
            
            print("Nothing happened for some reason.")

        if sum(1 for player in players if player.folded) == len(players) - 1:
            # The whole game should restart from the Pre-Flop state and all chips should be awarded to the player who didn't fold.
            # Pot should be reset to 0
            # self.context.setState(PreFlop())
            for player in players:
                if not player.folded:
                    winner = player
                    player.chips += pot[0]
            pot[0] = 0
            print("***RESULTS***")
            print(f"Pot: {self.context.pot[0]}")
            print()
            for player in players:
                if player == winner:
                    print(f"Winning players chip total: {winner}: {player.chips}")
                    print()
                else:
                    print(f"Remaining players: {player}: {player.chips}")
                    print()
            # Changing the state is unnecessary unless we advance to the next betting round.
            # All players must have their folded states reset.
            for player in players:
                player.unfold()
            for player in players:
                if player.hasButton:
                    button_holder = players.index(player)
                    new_button_holder = players[(button_holder + 1) % len(players)]
                    player.passButton()
            players[players.index(new_button_holder)].takeButton()

            for player in players:
                player.current_round_bet = 0
            
            self.context.setState(PreFlop())

        else:
            print("Made it to River")
            print()
            # The next state should know who folded. Maybe I should make that a player attribute.
            for player in players:
                player.current_round_bet = 0

            self.context.setState(River())

class River(State):
    # All community cards revealed. The showdown occurs at the end of this hand. Choose winner will be called for any players who haven't folded.
    def placeBets(self):
        # Checking is now available, but only to the first person to start the round.
        # At this point, I should display the first three community cards.
        commands = ["bet", "raise", "call", "check", "fold"]
        called = set()
        checked = set()
        players = self.context.players
        pot = self.context.pot
        # Current max ante only increases in a round if someone raises
        current_max_ante = PokerGame.big_blind
        dealer = [player for player in players if player.hasButton == True][0]
        turn = players.index(dealer) + 1
        # under_the_gun = players[(turn + 2) % len(players)]
        bet_count = 0
        print(f"Current dealer: {dealer}")

        while len(called) + sum(1 for player in players if player.folded) < len(players) \
            and sum(1 for player in players if player.folded) < len(players) - 1 \
                and not all(player in checked for player in players) \
                    and len(checked) + sum(1 for player in players if player.folded) < len(players):

            command = ''
            player = players[turn % len(players)]
            print("It's", player.name + "'s turn")
            print()

            if player.folded:
                print(f"Player {player} folded.")
                print()
                turn += 1
                continue

            print("Community cards:", list(card.faceUp().getCard() for card in self.context.community.getCardObjects()))
            print()

            # if player.isUser:
            print(player.getHand())

            while command.lower() not in commands:
                if bet_count == 0:
                    command = input("Check, bet, or fold: ").lower()
                else:
                    command = input("Call, raise, or fold: ").lower()
            
            if command == "bet":
                bet_count += 1
                checked = set()
                ante = PokerGame.big_blind
                if player not in called:
                    called.add(player)

                player.anteUp(ante)
                pot[0] += ante
                turn += 1

                print(f"{player} placed a bet.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                # print(f"{called=}")
                print()
                continue
            
            if command == "check":
                checked.add(player)
                turn += 1

                print(f"{player} checked.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print(f"{checked=}")
                print()
                continue
            
            if command == "call":
                if player not in called:
                    called.add(player)
                
                ante = current_max_ante - player.current_round_bet

                if ante == 0:
                    break

                player.anteUp(ante)
                pot[0] += ante
                turn += 1
                print(f"{player} called.")
                print(f"{player} now has {player.getChips()} chips.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                # print(f"{called=}")
                print()
                continue
            
            if command == "raise":
                called = {player}
                current_max_ante += player.current_round_bet + self.context.fixed_raise
                
                ante = current_max_ante - player.current_round_bet
                
                player.anteUp(ante)
                pot[0] += ante
                turn += 1

                print(f"{player} raised.")
                print(f"{player} now has {player.getChips()} chips.")
                # print(f"{called=}")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print()
                continue
            
            if command == "fold":
                player.fold()
                turn += 1
                print(f"{player} folded.")
                print(f"Pot: {pot[0]}")
                print(f"Turn: {turn}")
                print()
                continue
            
            print("Nothing happened for some reason.")

        if sum(1 for player in players if player.folded) == len(players) - 1:
            # The whole game should restart from the Pre-Flop state and all chips should be awarded to the player who didn't fold.
            # Pot should be reset to 0
            # self.context.setState(PreFlop())
            # No need for a showdown if all players but one folded.
            for player in players:
                if not player.folded:
                    winner = player
                    player.chips += pot[0]
            pot[0] = 0
            print("***RESULTS***")
            print()
            print(f"Pot: {self.context.pot[0]}")
            print()
            for player in players:
                if player == winner:
                    print(f"Winning players chip total: {winner}: {player.chips}")
                    print()
                else:
                    print(f"Remaining players: {player}: {player.chips}")
                    print()
            # Changing the state is unnecessary unless we advance to the next betting round.
            # All players must have their folded states reset.
            for player in players:
                player.unfold()

            for player in players:
                if player.hasButton:
                    button_holder = players.index(player)
                    new_button_holder = players[(button_holder + 1) % len(players)]
                    player.passButton()
            players[players.index(new_button_holder)].takeButton()

            for player in players:
                player.current_round_bet = 0
            
            self.context.setState(PreFlop())

        else:
            # Need to finish this. The pot needs to be distributed. <-- Finished
            print("Back to PreFlop. But first...")
            print("*******************SHOWDOWN!!!!!!!!!*******************")
            print()

            potential_victors = {player.name:player.getHandObj() for player in players if not player.folded}
            potential_victors["Community"] = self.context.community
            print(f"{potential_victors=}")

            winners = chooseWinner(potential_victors)
            winners_labels = [player for player, hand in winners]
            print(f"{winners_labels=}")

            # Distribute pot by winner or whoever's closest to dealer.
            remainder = pot[0] % len(winners_labels)
            split = pot[0] // len(winners_labels)
            for w in winners_labels:
                for player in players:
                    if player.name == w:
                        players[players.index(player)].chips += split
            
            index = players.index(dealer)
            while remainder > 0:
                if players[index] in winners_labels:
                    player.chips += 1
                    remainder -= 1
                index += 1

            print("***RESULTS***")
            print(f"Pot: {self.context.pot[0]}")
            for player, hand in winners:
                print(f"Winning player: {player}")
                print(f"Winning hand: {hand}")
                index = [players.index(p) for p in players if p.name == player][0]
                print(f"Player's best five-card hand: {rank_hand(players[index].getHand(), self.context.community.getCards())}")
                print(f"Player's two cards: {players[index].getHand()}")
                print(f"Winning player's chip total: {player}: {players[index].chips}")
                print()
            
            for player in players:
                if player.name not in winners_labels and len(winners_labels) < len(players):
                    print(f"Losing player: {player.name}")
                    print(f"Player's best five-card hand: {rank_hand(player.getHand(), self.context.community.getCards())}")
                    print(f"Player's two cards: {player.getHand()}")
                    print(f"{[players.index(p) for p in players if p.name == player.name]}")
                    index = [players.index(p) for p in players if p.name == player.name][0]
                    print(f"Player's {player.name}: {players[index].chips}")
                    print()

            print(f"Community cards: {self.context.community.getCards()}")
            print()

            for player in players:
                player.current_round_bet = 0
            pot[0] = 0

            self.context.setState(PreFlop())

def generatePlayers(n, game_deck):
    players = [Player("P" + str(i), Hand(), 2000) if i != 0 else Player("P" + str(i), Hand(), 2000).takeButton().defineUser() for i in range(n)]

    for player in players:
        for j in range(2):
            player.addCard(game_deck.deal())

    return players

def sortCards(set_of_cards: list, reverse=False):
    # for i, card in enumerate(set_of_cards):
    #     if card[0] < set_of_cards[0][0]:
    #         set_of_cards[i], set_of_cards[0] = set_of_cards[0], set_of_cards[i]

    if reverse == False:
        while any(Deck.RANKS.index(set_of_cards[i][1]) > Deck.RANKS.index(set_of_cards[i+1][1]) for i in range(len(set_of_cards) - 1)):
            for i in range(len(set_of_cards) - 1):
                if Deck.RANKS.index(set_of_cards[i][1]) > Deck.RANKS.index(set_of_cards[i+1][1]):
                    set_of_cards[i], set_of_cards[i+1] = set_of_cards[i+1], set_of_cards[i]
        
        # while any(set_of_cards[i][0] > set_of_cards[i+1][0] and Deck.RANKS.index(set_of_cards[i][1]) == Deck.RANKS.index(set_of_cards[i+1][1])
        #           for i in range(len(set_of_cards) - 1)):
        #     for i in range(len(set_of_cards) - 1):
        #         if set_of_cards[i][0] > set_of_cards[i+1][0]:
        #             set_of_cards[i], set_of_cards[i+1] = set_of_cards[i+1], set_of_cards[i]
    else:
        while any(Deck.RANKS.index(set_of_cards[i][1]) < Deck.RANKS.index(set_of_cards[i+1][1]) for i in range(len(set_of_cards) - 1)):
            for i in range(len(set_of_cards) - 1):
                if Deck.RANKS.index(set_of_cards[i][1]) < Deck.RANKS.index(set_of_cards[i+1][1]):
                    set_of_cards[i], set_of_cards[i+1] = set_of_cards[i+1], set_of_cards[i]

        # while any(set_of_cards[i][0] < set_of_cards[i+1][0] and Deck.RANKS.index(set_of_cards[i][1]) == Deck.RANKS.index(set_of_cards[i+1][1])
        #           for i in range(len(set_of_cards) - 1)):
        #     for i in range(len(set_of_cards) - 1):
        #         if set_of_cards[i][0] < set_of_cards[i+1][0]:
        #             set_of_cards[i], set_of_cards[i+1] = set_of_cards[i+1], set_of_cards[i]
    return set_of_cards

def checkSort(card_list: list, reverse=False):
    suits = []
    for card in card_list:
        if card[0] not in suits:
            suits.append(card[0])

    if len(suits) == 1:
        if reverse == False:
            return sortCards(card_list)
        else:
            return sortCards(card_list, reverse=True)
    
    if reverse == False:
        while any(suits[i] > suits[i+1] for i in range(len(suits) - 1)):
            for i in range(len(suits) - 1):
                if suits[i] > suits[i+1]:
                    suits[i], suits[i+1] = suits[i+1], suits[i]
        suit = 0
        temp_list = [[]]
        # while any(card[0] == suits[suit] for card in card_list):
        #     temp_list.append()
        final_list = []
        while suit < len(suits):
            check_sum = sum(1 for card in card_list if card[0] == suits[suit])

            for card in card_list:
                # print(f"{suit=}")
                if suit == len(suits):
                    continue

                if card[0] == suits[suit]:
                    temp_list[suit].append(card)

                if len(temp_list[suit]) == check_sum:
                    temp_list[suit] = sortCards(temp_list[suit])
                    temp_list.append([])
                    suit += 1
        for lst in temp_list:
            final_list += lst
    else:
        while any(suits[i] < suits[i+1] for i in range(len(suits) - 1)):
            for i in range(len(suits) - 1):
                if suits[i] < suits[i+1]:
                    suits[i], suits[i+1] = suits[i+1], suits[i]
        suit = 0
        temp_list = [[]]
        # while any(card[0] == suits[suit] for card in card_list):
        #     temp_list.append()
        final_list = []
        while suit < len(suits):
            check_sum = sum(1 for card in card_list if card[0] == suits[suit])

            for card in card_list:
                # print(f"{suit=}")
                if suit == len(suits):
                    continue

                if card[0] == suits[suit]:
                    temp_list[suit].append(card)

                if len(temp_list[suit]) == check_sum:
                    temp_list[suit] = sortCards(temp_list[suit], reverse=True)
                    temp_list.append([])
                    suit += 1
        for lst in temp_list:
            final_list += lst
    return final_list

def isFlush(five_card_combo=[('c','5'),('c','10'),('c','J'),('c','4'),('c','7')]):
    if all(five_card_combo[i][0] == five_card_combo[0][0] for i in range(5)):
        return True
    return False

def isFlushSpecial(seven_card_combo=[('c','5'),('c','10'),('c','J'),('c','4'),('c','7'), ('d', '7'), ('h','7')]):
    
    if any(all(five_card_combo[i][0] == five_card_combo[0][0] for i in range(5)) for five_card_combo in combinations(seven_card_combo, 5)):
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

def isStraightSpecial(seven_card_combo=[('c','5'),('c','6'),('c','8'),('c','9'),('c','7'),('d','9'),('c','2')]):
    ace_to_ace_ranks = ("A",) + Deck.RANKS
    straights = tuple(zip(ace_to_ace_ranks, ace_to_ace_ranks[1:], ace_to_ace_ranks[2:], ace_to_ace_ranks[3:], ace_to_ace_ranks[4:]))

    for straight in straights:
        for five_card_combo in combinations(seven_card_combo, 5):
            if any(five_card_combo[i][1] == five_card_combo[j][1] for i in range(5) for j in range(5) if i != j):
                continue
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

def rank_hand(player_cards=[('d','K'),('h','K')], common_cards=[('s','K'),('d','7'),('s','8'),('c','8'),('h','7')]):
    if len(player_cards) == 5:
        print("FOUND THE PROBLEM. Community is treated as a player.")
        print("Realized this isn't actually a problem because 'Community' is excluded everywhere else.")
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
    print(f"{trio_checklist=}")
    print(f"{pair_checklist=}")
    print(f"{full_house_set=}")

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
    hand_ranks = ("High Card", "One Pair", "Two Pair", "Three-of-a-Kind", "Straight", "Flush", "Full House", "Four-of-a-Kind", "Straight Flush", "ROYAL STRAIGHT FLUSH")
    player_ranks = dict()
    for key in players.keys():
        ranking = hand_ranks.index(rank_hand(players[key].getCards(), players["Community"].getCards())[-1])
        player_ranks[key] = ranking
    print(f"{player_ranks=}")
    
    highest_rank = max(player_ranks[key] for key in player_ranks.keys() if key != "Community")
    highest_rank_players = [(key, rank_hand(players[key].getCards(), players['Community'].getCards()))
                            for key in player_ranks.keys() if player_ranks[key] == highest_rank and key != "Community"]
    print(f"{highest_rank_players=}")
    highest_rank_hands = {player:results for player, results in highest_rank_players}

    # test_hands = {'P0':((('c', 'Q'), ('c', 'Q'), ('s', 'J'), ('s', 'J'), ('d', '8')), 'Q', 'Two Pair'), 'P1':((('c', 'Q'), ('c', 'Q'), ('s', 'J'), ('s', 'J'), ('d', '8')), 'Q', 'Two Pair'), 'P2':((('c', 'Q'), ('c', 'Q'), ('s', 'J'), ('s', 'J'), ('d', '8')), 'Q', 'Two Pair'), 'P3':((('c', 'Q'), ('c', 'Q'), ('s', 'J'), ('s', 'J'), ('d', '8')), 'Q', 'Two Pair')}
    
    if len(highest_rank_hands) > 1:
       return breakTie(highest_rank_hands)
    
    winning_players = [(player, highest_rank_hands[player]) for player in highest_rank_hands.keys()]
    return winning_players

# Probability of getting a particular hand.
# 1. Royal Straight Flush: A, K, Q, J, 10 all of the same suit. There are 4 of these. The problem is there are 7 cards in a hand. The best 5 cards
# are chosen from that.
print(f"Probability of getting a royal flush: {4 * m.comb(47, 2) / m.comb(52, 7) * 100=}")
print("In fractional form", 4 * m.comb(47, 2), "/", (m.comb(52, 7)))

# 2. Straight Flush excluding royal flushes.
print(f"Probability of getting a straight flush that isn't regal: {4 * 9 * m.comb(46, 2) / m.comb(52, 7) * 100=}")
print("In fractional form", 4 * 9 * m.comb(46, 2), "/", (m.comb(52, 7)))

# 3. Four-of-a-kind.
print(f"Probability of getting four-of-a-kind: {13 * m.comb(48, 3) / m.comb(52, 7) * 100=}")
print("In fractional form", 13 * m.comb(48, 3), "/", (m.comb(52, 7)))

# 4. Full House. The frequency of full_house is 3,473,184 by brute force
f_full_house = 13 * m.comb(4, 3) * 12 * m.comb(4, 2) * m.comb(46, 2) - 12 * m.comb(4, 3) * 78 * m.comb(4, 3) * 44
f_full_house_2 = 13 * m.comb(4, 3) * 12 * m.comb(4, 2) * m.comb(46, 2) - 13 * m.comb(4, 3) * 12 - 78 * m.comb(4, 3) * 45
f_full_house = 3473184
print(f"Probability of getting full house: {f_full_house / m.comb(52, 7) * 100=}")
print("In fractional form", f_full_house, "/", (m.comb(52, 7)))

# 5. Flush.
f_flush = 4 * m.comb(13, 5) * m.comb(47, 2) - 36 * m.comb(46, 2) - 4 * m.comb(47, 2)
print(f"Probability of getting flush: {f_flush / m.comb(52, 7) * 100=}")
print("In fractional form", f_flush, "/", (m.comb(52, 7)))

def generateFullHouse():
    deck = Deck()
    for full_hand in combinations(deck.getCards(), 7):
        trio_checklist = {trio for trio in combinations(full_hand, 3) if isTrio(trio)}
        # print(f"{trio_checklist=}")
        pair_checklist = {pair for pair in combinations(full_hand, 2) if isPair(pair)}
        # print(f"{pair_checklist=}")
        full_house_set = trio_checklist ^ pair_checklist
        # print(f"{full_house_set=}")
        full_houses = set()

        if len(full_house_set) > 4:
            full_houses.add(full_hand)
    
    print(f"{full_houses=}")
        
    return full_houses

def isFullHouse(full_hand = [('d','K'),('h','K'),('c','8'),('c','K'),('s','A'),('d','A'),('h','A')]):
    # for hand in combinations(full_hand, 5):
    #     if isQuad(hand) or isFlush(hand) or isStraight(hand):
    #         return False

    if any(isFlush(hand) for hand in combinations(full_hand, 5)):
        return False
    
    if any(isQuad(hand) for hand in combinations(full_hand, 4)):
        return False
    
    trios = [trio for trio in combinations(full_hand, 3) if isTrio(trio)]
    pairs = [pair for pair in combinations(full_hand, 2) if isPair(pair)]

    # print(f"{trios=}")
    # print(f"{pairs=}")
    if not (trios and pairs):
        return False

    # trio_cards = {card for trio in trios for card in trio}
    # pair_cards = {card for pair in pairs for card in pair}

    # if any(card in trio for trio in trios for pair in pairs for card in pair):
    #     return False
    
    for trio in trios:
        for pair in pairs:
            if not any(card in trio for card in pair):
                # print(f"{trio=}")
                # print(f"{pair=}")
                return True
    return False

deck = Deck()
# test = [[('d','K'),('h','K'),('c','8'),('c','K'),('s','A'),('d','A'),('h','A')], [('d','K'),('h','K'),('c','8'),('c','K'),('s','A'),('c','A'),('h','A')]]
# for hand in test:
#     if isFullHouse(hand):
#         h = checkSort(list(hand))
#         TH_full_houses.add(tuple(h))

# print(f"{sum(1 for hand in combinations(deck.getCards(), 7) if isFullHouse(hand))=}")
print(f"{sum(1 for hand in combinations(deck.getCards(), 7) if isFlushSpecial(hand) and not isStraightSpecial(hand))=}")

# if __name__ == "__main__":
#     poker_game = PokerGame(4, PreFlop())
#     continue_game = True
#     count = 0
#     check = ''

#     while continue_game:
#         poker_game.placeBets()
#         count += 1

#         while count > 0 and type(poker_game._state) == type(PreFlop()):
#             while not (check == "y" or check == "n"):
#                 check = input("Keep playing? (Y/N) ").lower()
#             if check == 'n':
#                 continue_game = False
#                 break
#             else:
#                 break