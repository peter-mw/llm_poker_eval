"""Poker utilities for hand generation and equity calculation."""
import random
from treys import Card, Evaluator, Deck
from itertools import combinations
from typing import List, Tuple


def card_to_string(card_int: int) -> str:
    """Convert treys card integer to readable string like 'Ah', 'Kd'."""
    return Card.int_to_str(card_int)


def string_to_card(card_str: str) -> int:
    """Convert string like 'Ah', 'Kd' to treys card integer."""
    return Card.new(card_str)


def generate_random_scenario(seed: int = None) -> dict:
    """Generate a random poker scenario with hero cards, board, and opponent range.
    
    Returns:
        dict with keys: hero_cards, board, opponent_range_desc, opponent_cards, seed
    """
    if seed is not None:
        random.seed(seed)
    
    deck = Deck()
    
    # Deal hero cards
    hero_cards = deck.draw(2)
    
    # Deal board (5 community cards)
    board = deck.draw(5)
    
    # Choose opponent range type and deal appropriate cards
    range_types = [
        ("any two cards", "random"),
        ("pocket pair", "pair"),
        ("suited cards", "suited"),
        ("broadway cards (T or higher)", "broadway"),
        ("connected cards", "connected"),
    ]
    
    range_desc, range_type = random.choice(range_types)
    
    # Deal opponent cards matching the range
    max_attempts = 100
    opponent_cards = None
    
    for _ in range(max_attempts):
        # Get available cards (not in hero hand or board)
        available_cards = list(Deck().cards)
        for card in hero_cards + board:
            if card in available_cards:
                available_cards.remove(card)
        
        # Try to find opponent cards matching range
        opp_card1 = random.choice(available_cards)
        available_cards.remove(opp_card1)
        opp_card2 = random.choice(available_cards)
        
        if is_valid_for_range([opp_card1, opp_card2], range_type):
            opponent_cards = [opp_card1, opp_card2]
            break
    
    if opponent_cards is None:
        # Fallback to random cards
        opponent_cards = deck.draw(2)
        range_desc = "any two cards"
    
    return {
        "hero_cards": hero_cards,
        "board": board,
        "opponent_range_desc": range_desc,
        "opponent_cards": opponent_cards,
        "seed": seed
    }


def is_valid_for_range(cards: List[int], range_type: str) -> bool:
    """Check if cards match the specified range type."""
    if range_type == "random":
        return True
    
    rank1 = Card.get_rank_int(cards[0])
    rank2 = Card.get_rank_int(cards[1])
    suit1 = Card.get_suit_int(cards[0])
    suit2 = Card.get_suit_int(cards[1])
    
    if range_type == "pair":
        return rank1 == rank2
    elif range_type == "suited":
        return suit1 == suit2
    elif range_type == "broadway":
        # Broadway = T, J, Q, K, A (ranks 0-4 in treys)
        return rank1 <= 4 and rank2 <= 4
    elif range_type == "connected":
        return abs(rank1 - rank2) == 1 or (rank1 == 0 and rank2 == 12) or (rank1 == 12 and rank2 == 0)
    
    return True


def calculate_exact_equity(hero_cards: List[int], board: List[int], 
                           opponent_cards: List[int]) -> float:
    """Calculate exact equity using hand evaluation.
    
    Returns equity as a percentage (0-100).
    """
    evaluator = Evaluator()
    
    hero_score = evaluator.evaluate(board, hero_cards)
    opponent_score = evaluator.evaluate(board, opponent_cards)
    
    # In treys, lower score = better hand
    if hero_score < opponent_score:
        return 100.0  # Hero wins
    elif hero_score > opponent_score:
        return 0.0    # Hero loses
    else:
        return 50.0   # Tie


def calculate_range_equity(hero_cards: List[int], board: List[int],
                           range_desc: str, num_simulations: int = 1000) -> float:
    """Calculate equity against a range by Monte Carlo simulation.
    
    Returns equity as a percentage (0-100).
    """
    evaluator = Evaluator()
    hero_score = evaluator.evaluate(board, hero_cards)
    
    # Create deck without hero cards and board
    available_cards = list(Deck().cards)
    for card in hero_cards + board:
        available_cards.remove(card)
    
    # Determine range type
    if "pair" in range_desc.lower():
        range_type = "pair"
    elif "suited" in range_desc.lower():
        range_type = "suited"
    elif "broadway" in range_desc.lower():
        range_type = "broadway"
    elif "connected" in range_desc.lower():
        range_type = "connected"
    else:
        range_type = "random"
    
    wins = 0
    ties = 0
    total = 0
    
    # Monte Carlo simulation
    for _ in range(num_simulations):
        # Sample opponent hand matching range
        max_attempts = 50
        for _ in range(max_attempts):
            opp_cards = random.sample(available_cards, 2)
            if is_valid_for_range(opp_cards, range_type):
                break
        else:
            continue  # Skip if can't find valid hand
        
        opp_score = evaluator.evaluate(board, opp_cards)
        
        if hero_score < opp_score:
            wins += 1
        elif hero_score == opp_score:
            ties += 1
        
        total += 1
    
    if total == 0:
        return 50.0  # Default if no simulations
    
    equity = ((wins + ties * 0.5) / total) * 100
    return equity


def format_scenario(scenario: dict) -> str:
    """Format scenario for display in prompt."""
    hero_str = [card_to_string(c) for c in scenario["hero_cards"]]
    board_str = [card_to_string(c) for c in scenario["board"]]
    
    return f"""Hero cards: {hero_str}
Board: {board_str}
Opponent range: {scenario["opponent_range_desc"]}"""
