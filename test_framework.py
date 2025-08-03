#!/usr/bin/env python3
"""
Yut AI Testing Framework
========================

This script provides a comprehensive testing suite for the Yut AI project.
Use it to test your algorithms, run tournaments, and debug issues.
"""

import sys
import time
import traceback
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

import yut.engine
import yut.rule
import example_player


def test_basic_functionality():
    """Test that the basic game engine works."""
    print("🧪 Testing basic functionality...")
    
    try:
        # Test game engine import
        engine = yut.engine.GameEngine()
        print("✅ Game engine imported successfully")
        
        # Test player creation
        player1 = example_player.ExamplePlayer()
        player2 = example_player.ExamplePlayer()
        print("✅ Players created successfully")
        
        # Test a simple game
        winner = engine.play(player1, player2, seed=42)
        print(f"✅ Game completed, winner: Player {winner + 1}")
        
        return True
        
    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        traceback.print_exc()
        return False


def test_game_logging():
    """Test the game logging functionality."""
    print("\n📝 Testing game logging...")
    
    try:
        engine = yut.engine.GameEngine()
        player1 = example_player.ExamplePlayer()
        player2 = example_player.ExamplePlayer()
        
        # Test event logger
        event_logger = yut.engine.EventLogger()
        winner = engine.play(player1, player2, seed=42, game_event_listener=event_logger)
        
        print(f"✅ Game logged, {len(event_logger.events)} events recorded")
        
        # Test saving/loading
        log_file = "test_game.log"
        event_logger.save(log_file)
        print(f"✅ Game saved to {log_file}")
        
        # Test loading
        new_logger = yut.engine.EventLogger()
        new_logger.load(log_file)
        print(f"✅ Game loaded, {len(new_logger.events)} events")
        
        # Cleanup
        Path(log_file).unlink()
        print("✅ Cleanup completed")
        
        return True
        
    except Exception as e:
        print(f"❌ Game logging test failed: {e}")
        traceback.print_exc()
        return False


def test_rule_functions():
    """Test various rule functions."""
    print("\n🎲 Testing rule functions...")
    
    try:
        # Test next_position
        next_pos = yut.rule.next_position(5, 3, True)
        print(f"✅ next_position(5, 3, True) = {next_pos}")
        
        # Test make_move
        result = yut.rule.make_move((0,1,2,3), (4,5,6,7), 0, 2, True)
        legal, my_pos, enemy_pos, caught = result
        print(f"✅ make_move result: legal={legal}, caught={caught}")
        
        # Test random_cast
        cast = yut.rule.random_cast()
        print(f"✅ random_cast: {cast}")
        
        # Test enumerate outcomes
        outcomes, probs = yut.rule.enumerate_all_cast_outcomes(depth=1)
        print(f"✅ enumerate_all_cast_outcomes: {len(outcomes)} outcomes")
        
        return True
        
    except Exception as e:
        print(f"❌ Rule functions test failed: {e}")
        traceback.print_exc()
        return False


def run_tournament(player1, player2, num_games=10, verbose=False):
    """Run a tournament between two players."""
    engine = yut.engine.GameEngine()
    player1_wins = 0
    
    print(f"\n🏆 Running tournament: {player1.name()} vs {player2.name()}")
    print(f"   Games: {num_games}")
    
    start_time = time.time()
    
    for i in range(num_games):
        try:
            winner = engine.play(player1, player2, seed=i)
            if winner == 0:
                player1_wins += 1
            
            if verbose and (i + 1) % max(1, num_games // 10) == 0:
                progress = (i + 1) / num_games * 100
                print(f"   Progress: {progress:.0f}% ({i + 1}/{num_games})")
                
        except Exception as e:
            print(f"❌ Game {i + 1} failed: {e}")
            continue
    
    elapsed = time.time() - start_time
    win_rate = player1_wins / num_games
    
    print(f"   Results: {player1.name()} won {player1_wins}/{num_games} ({win_rate:.1%})")
    print(f"   Time: {elapsed:.2f}s ({elapsed/num_games:.3f}s per game)")
    
    return win_rate


def test_available_algorithms():
    """Test all available algorithm implementations."""
    print("\n🤖 Testing available algorithms...")
    
    algorithms = []
    
    # Test example_player
    try:
        import example_player
        algorithms.append(("ExamplePlayer", example_player.ExamplePlayer()))
        print("✅ example_player.py loaded")
    except Exception as e:
        print(f"❌ example_player.py failed: {e}")
    
    # Test interactive_player
    try:
        import interactive_player
        print("✅ interactive_player.py loaded (not testing interactively)")
    except Exception as e:
        print(f"❌ interactive_player.py failed: {e}")
    
    # Test other algorithms (non-interactive only)
    algorithm_files = [
        ("algo_202406", "MyAlgo"),
        ("bot_final_v0", "ExamplePlayer"),
        ("botv2", "bot"),
        ("sandbox2", "MyAlgo"),
    ]
    
    for module_name, class_name in algorithm_files:
        try:
            module = __import__(module_name)
            player_class = getattr(module, class_name)
            player = player_class()
            algorithms.append((f"{module_name}.{class_name}", player))
            print(f"✅ {module_name}.py loaded")
        except Exception as e:
            print(f"❌ {module_name}.py failed: {e}")
    
    # Run mini-tournament between available algorithms
    if len(algorithms) >= 2:
        print(f"\n🎮 Mini-tournament with {len(algorithms)} algorithms:")
        baseline = algorithms[0][1]  # Use first algorithm as baseline
        
        for name, player in algorithms[1:]:
            try:
                win_rate = run_tournament(player, baseline, num_games=5)
                print(f"   {name} vs baseline: {win_rate:.1%} win rate")
            except Exception as e:
                print(f"   ❌ {name} tournament failed: {e}")
    
    return len(algorithms)


def demonstrate_visualization():
    """Demonstrate board visualization."""
    print("\n🎨 Demonstrating board visualization...")
    
    try:
        print("Sample board state:")
        yut.rule.print_board_positions(
            (0, 5, 15, 29), 
            (1, 10, 20, 30),
            "Player 1", 
            "Player 2"
        )
        print("✅ Board visualization works")
        
        print("\nCustom visualization (position * 2):")
        yut.rule.print_board_custom(
            annotation=lambda pos: str(pos * 2),
            blank=0
        )
        print("✅ Custom visualization works")
        
        return True
        
    except Exception as e:
        print(f"❌ Visualization test failed: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all tests and demonstrations."""
    print("=" * 60)
    print("🎯 YUT AI PROJECT TEST SUITE")
    print("=" * 60)
    
    test_results = []
    
    # Run all tests
    test_results.append(("Basic Functionality", test_basic_functionality()))
    test_results.append(("Game Logging", test_game_logging()))
    test_results.append(("Rule Functions", test_rule_functions()))
    test_results.append(("Visualization", demonstrate_visualization()))
    
    # Test algorithms
    num_algorithms = test_available_algorithms()
    test_results.append(("Available Algorithms", num_algorithms > 0))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:25} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if num_algorithms > 0:
        print(f"Found {num_algorithms} working algorithms")
    
    if passed == total:
        print("\n🎉 All tests passed! Your Yut AI environment is ready!")
        print("\nNext steps:")
        print("1. Study the example implementations")
        print("2. Implement your own MyAlgo class")
        print("3. Test against other algorithms")
        print("4. Submit for the competition!")
    else:
        print(f"\n⚠️  {total - passed} tests failed. Please check the errors above.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
