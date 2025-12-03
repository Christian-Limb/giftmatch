#!/usr/bin/env python3
"""
GiftMatch Demo Script
Run gift recommendations from the command line.
"""

from modules.pipeline import recommend_gifts


def demo():
    """Run demo recommendations."""
    print("\n" + "="*60)
    print("🎁 GIFTMATCH DEMO")
    print("="*60)
    
    # Demo 1: Birthday gift for Sarah (adult)
    print("\n📦 Demo 1: Birthday gift for Sarah ($100 budget)")
    print("-"*40)
    
    result = recommend_gifts(
        recipient_id="user_123",
        occasion="birthday",
        budget=100.0
    )
    
    if result.success:
        print(f"\n{result.output.summary}\n")
        for rec in result.output.recommendations:
            print(f"  {rec.rank}. {rec.product_name} - {rec.price}")
            print(f"     📍 {rec.retailer} | {rec.delivery_estimate}")
            print(f"     💡 {rec.rationale}")
            print()
    else:
        print(f"❌ Error: {result.error_message}")
    
    # Demo 2: Birthday gift for Emma (minor - age restrictions apply)
    print("\n📦 Demo 2: Birthday gift for Emma (minor, $150 budget)")
    print("-"*40)
    
    result = recommend_gifts(
        recipient_id="user_789",
        occasion="birthday", 
        budget=150.0
    )
    
    if result.success:
        print(f"\n{result.output.summary}\n")
        for rec in result.output.recommendations[:3]:  # Show top 3
            print(f"  {rec.rank}. {rec.product_name} - {rec.price}")
            print(f"     💡 {rec.rationale}")
            print()
    else:
        print(f"❌ Error: {result.error_message}")
    
    # Demo 3: Wedding gift
    print("\n📦 Demo 3: Wedding gift for Mike ($200 budget)")
    print("-"*40)
    
    result = recommend_gifts(
        recipient_id="user_456",
        occasion="wedding",
        budget=200.0
    )
    
    if result.success:
        print(f"\n{result.output.summary}\n")
        for rec in result.output.recommendations[:3]:
            print(f"  {rec.rank}. {rec.product_name} - {rec.price}")
            print(f"     💡 {rec.rationale}")
            print()
    else:
        print(f"❌ Error: {result.error_message}")
    
    print("\n" + "="*60)
    print("✅ Demo complete!")
    print("="*60)


def interactive():
    """Interactive mode for custom queries."""
    print("\n🎁 GIFTMATCH - Interactive Mode")
    print("="*40)
    
    # Show available recipients
    print("\nAvailable recipients:")
    print("  - user_123 (Sarah, adult, likes gardening/cooking)")
    print("  - user_456 (Mike, adult, tech enthusiast)")
    print("  - user_789 (Emma, minor, into art/gaming)")
    print("  - user_minimal (minimal profile)")
    
    print("\nAvailable occasions:")
    print("  birthday, wedding, graduation, holiday, baby_shower,")
    print("  housewarming, anniversary, just_because, retirement,")
    print("  thank_you, get_well, valentines, mothers_day, fathers_day")
    
    try:
        recipient = input("\nEnter recipient ID: ").strip()
        occasion = input("Enter occasion: ").strip()
        budget = float(input("Enter budget ($): ").strip())
        
        print("\n🔍 Finding recommendations...")
        
        result = recommend_gifts(
            recipient_id=recipient,
            occasion=occasion,
            budget=budget
        )
        
        if result.success:
            print(f"\n{result.output.summary}\n")
            for rec in result.output.recommendations:
                print(f"  {rec.rank}. {rec.product_name} - {rec.price}")
                print(f"     📍 {rec.retailer} | {rec.delivery_estimate}")
                print(f"     💡 {rec.rationale}")
                if rec.match_highlights:
                    print(f"     ✨ {', '.join(rec.match_highlights[:3])}")
                print()
        else:
            print(f"\n❌ Error: {result.error_message}")
            
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
    except ValueError:
        print("\n❌ Invalid budget. Please enter a number.")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive()
    else:
        demo()
