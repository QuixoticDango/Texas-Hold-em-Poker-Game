import numpy as np
import random
from itertools import combinations

# class Deck():
#     def __init__(self, cards, dealt = set()):
#         self.state = cards
#         self.dealt = dealt
    
#     def shuffleDeck(self):
#         random.shuffle(self.state)

#     def getDeck(self):
#         return self.state
    
#     def dealCards(self, dic):
#         i = 0
#         while i < 2:
#             for p in dic.keys():
#                 dic[p].append(self.state[-1])
#                 self.dealt.add(self.state[-1])
#                 del self.state[-1]
#             i += 1
#         dic['community'] = [self.state[i] for i in range(-1, -6, -1)]
#         self.state = self.state[:-5]
#         return dic
    
# def isStraight(hand):
#     v = ('A', '2', '3', '4', '5', '6', '7', '8', '9', 'J', 'Q', 'K', 'A')
#     global cardRank
#     cardRank = v[1:]
#     vals = tuple(c[1] for c in hand)
#     for h in zip(v, v[1:], v[2:], v[3:], v[4:]):
#         score = 0
#         for c in vals:
#             if c in h:
#                 score += 1
#             if score == 5:
#                 return True
#     return False

# def isFlush(hand):
#     a,b,c,d,e = hand
#     if a[0] == b[0] == c[0] == d[0] == e[0]:
#         return True
#     return False
    
# def rankHand(hand, common):
#     handType = ('high card', 'two of a kind', 'two pair', 'three of a kind', 'straight', 'flush', 'full house',
#         'four of a kind', 'straight flush')
#     v = ('A', '2', '3', '4', '5', '6', '7', '8', '9', 'J', 'Q', 'K', 'A')
#     global cardRank
#     cardRank = v[1:]
#     handType = 0

#     # Check for straight flush
#     fullHand = hand + common
#     print(fullHand)
#     highHandLst = []
#     playerHighHand = []
#     for h in combinations(fullHand, 5):
#         if isFlush(h) and isStraight(h):
#             print('Straight flush')
#             handType = 8
#             highHandLst.append(h)
    
#     # Break tie
#     if handType == 8:
#         handRank = []
#         if len(highHandLst) > 1:
#             for h in highHandLst:
#                 if any(c[1] == 'A' for i,c in enumerate(h)) and not any(c[1] == '2' for i,c in enumerate(h)):
#                     playerHighHand.append((h,handType[handType.index('straight flush')]))
#                     return playerHighHand
#                 highCard = max(cardRank.index(t) for c in h for s,t in c)
#                 handRank.append((highCard, h))
#             playerHighHand = [(h, handType[handType.index('straight flush')]) for r,h in handRank if r == max(r for r,h in handRank)]
#             return playerHighHand
    
#     # Check for four of a kind
#     for a,b,c,d in combinations(fullHand, 4):
#         if a[1] == b[1] == c[1] == d[1]:
#             print("Four of a kind")
#             print(a[1], b[1], c[1], d[1])
#             handType = 7
#             highHandLst.append(h)  
    
#     # Break tie. For four of a kind, there's no need to break a potential tie within a given hand.
#     # if handType == 7:
#     #     highCard = [(h, max(cardRank.index(h[0][1]) for h in highHandLst)) for h in highHandLst if len(highHandLst) > 0]

#     #     print(f"{highCard=}")

#     # Check for full house
#     # Check for three of a kind first
#     potentialFullHouse = []
#     for a,b,c in combinations(fullHand, 3):
#         if a[1] == b[1] == c[1]:
#             potentialFullHouse.append(h)
    
#     fullHouses = []
#     for h in potentialFullHouse:
#         otherCards = [c for c in fullHand if c not in h]
#         print(f"{otherCards=}")
#         for l in combinations(otherCards, 2):
#             if l[0][1] == l[1][1]:
#                 print('full house')
#                 handType = 6
#                 fullHouses.append(h)
    
#     # Break tie
#     #
#     # ...
#     #

#     # Check for flush
#     if any(isFlush(h) for h in combinations(fullHand, 5)):
#         print('flush')
#         handType = 5
    
#     # Break tie
#     #
#     # ...
#     #

#     # Check for straight
#     if any(isStraight(h) for h in combinations(fullHand, 5)):
#         print('straight')
#         handType = 4
    
#     # Break tie
#     #
#     # ...
#     #

#     # Check for three of a kind
#     for h in combinations(fullHand, 3):
#         if h[0][1] == h[1][1] == h[2][1]:
#             print('three of a kind')
#             handType = 3
    
#     # Break tie
#     #
#     # ...
#     #

#     # Check for two pair
#     potentialTwoPair = []
#     for h in combinations(fullHand, 2):
#         if h[0][1] == h[1][1]:
#             potentialTwoPair.append(h)
    
#     if len(potentialTwoPair) > 1:
#         print('two pair')
#         handType = 2

#     # Break tie
#     #
#     # ...
#     #

#     # Check for pair
#     for h in combinations(fullHand, 2):
#         if h[0][1] == h[1][1]:
#             print('pair')
#             handType = 1
    
#     # If no other handType is present, then the hand with the highest card wins
#     print('high card')


# def generatePlayers(numPlayers):
#     playerDict = {"P" + str(i):[] for i in range(numPlayers)}
#     return playerDict

# suits = ('d', 'h', 'c', 's')
# values = ('2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A')
# deck = [suit + value for suit in suits for j,value in enumerate(values)]

# d = Deck(deck)
# d.shuffleDeck()
# newDeck = d.getDeck()

# # print(d.dealCards(generatePlayers(4)))

# k = ['c6', 'h7']
# print(rankHand(k, ['s7','s8','d7','h8', 'sA']))

# class card():
#     face_cards = ('J','Q','K','A')
#     number_cards = ('2','3','4','5','6','7','8','9','10')
#     def __init__(self, suit, value, show=False):
#         self.suit = suit
#         self.value = value
#         self.show = show
    
#     def __str__(self):
#         cardStr = ''
#         if self.suit == 's':
#             if card.face_cards.index(self.value) == 0:
#                 cardStr == 'Jack of Spades'
#             elif 
'''A card "has a" suit and a value.'''

def game():
    pass


def isStraight(player_hand=[('c','7'), ('s','8')], common_cards=[('h','9'), ('d','10'), ('s','J'), ('d','Q'), ('c','J')]):
    # Returns the highest ranked straight in the player's hand.

    full_hand = player_hand + common_cards
    straights = tuple(zip(types, types[1:], types[2:], types[3:], types[4:]))
    # print(straights)
    player_straights = []

    for hand in combinations(full_hand, 5):
        print(f"{hand=}")
        for straight in straights:
            if all(hand[i][1] in straight for i in range(5)) and all(hand[i][1] != hand[j][1] for i in range(5) for j in range(5) if i != j):
                high_card = max(types.index(hand[i] for i in range(5)))
                player_straights.append(hand)

    print(len(player_straights))
    print(player_straights)

def isFlush(player_hand, commmon_cards):
    # Returns highest ranked flush in the player's hand.
    a,b,c,d,e = hand
    if a[0] == b[0] == c[0] == d[0] == e[0]:
        return True
    return False


suits = ('d', 'h', 'c', 's')
types = ('A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K')
deck = [(suit, type) for suit in suits for type in types]
# print(deck)

isStraight()