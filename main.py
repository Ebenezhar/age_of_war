#configuration for Django settings
from django.conf import settings

if not settings.configured:
    settings.configure(
        USE_I18N=False,
        USE_L10N=False,
        USE_TZ=True,
    )

import django
import itertools
django.setup()

###################################

class AgeOfWar:
    def __init__(self):
        self.valid_units = [
            "Militia", "Spearmen", "HeavyCavalry", "CavalryArcher", "FootArcher", "LightCavalry"
        ]
        self.advantage_mapper = {
            "Militia":("Spearmen", "LightCavalry"),
            "Spearmen": ("LightCavalry", "HeavyCavalry"),
            "LightCavalry": ("FootArcher", "CavalryArcher"),
            "HeavyCavalry":("Militia", "FootArcher", "LightCavalry" ),
            "CavalryArcher":("Spearmen", "HeavyCavalry"),
            "FootArcher":("Militia", "CavalryArcher")
        }

    def generate_win_combination_oops_concept(self,user_clan:str,opponent_clan:str)->str:
        try:
            user_clan = self._convert_to_dict(user_clan)
            opponent_clan = self._convert_to_dict(opponent_clan)

            user_clan_list = [k for k in user_clan]
            opponent_clan_list = [k for k in opponent_clan]

            original_order = user_clan_list[:]

            while True:
                wins = 0
                for ind in range(len(user_clan_list)):
                    my_class = user_clan_list[ind]
                    opp_class = opponent_clan_list[ind]
                    outcome = self.battle_outcome(my_class, user_clan[my_class], opp_class, opponent_clan[opp_class])
                    if outcome == "Win":
                            wins += 1
                if wins >=3:
                        return "".join(f"{clan}#{user_clan[clan]}" for clan in user_clan_list)
                # rotate
                user_clan_list = user_clan_list[1:] + user_clan_list[:1]

                # if we rotated back → no chance of winning
                if user_clan_list == original_order:
                    return "There is no chance of winning"


        except Exception as e:
            return f"Unable to find the combination due to{str(e)}"




    def generate_win_combination(self,user_clan:str,opponent_clan:str)->str:
        try:
            user_clan = self._convert_to_dict(user_clan)
            opponent_clan = self._convert_to_dict(opponent_clan)

            my_items = list(user_clan.items())
            opp_items = list(opponent_clan.items())
            
            for perm in itertools.permutations(my_items, len(my_items)):
                wins = 0
                result_lines = []
                for (my_class, my_count), (opp_class, opp_count) in zip(perm, opp_items):
                    outcome = self.battle_outcome(my_class, my_count, opp_class, opp_count)
                    result_lines.append((my_class, my_count, opp_class, opp_count, outcome))
                    if outcome == "Win":
                        wins += 1
                if wins >= 3:
                    arranged = ";".join([f"{c}#{n}" for c, n in perm])
                    return arranged
            return  "There is no chance of winning"

        except Exception as e:
            return f"Unable to find the combination due to{str(e)}"
        
    def _convert_to_dict(self, clan_string: str) -> dict:
        """
        Convert the clan string to a dictionary of units and their counts.
        """
        units = clan_string.split(';')
        result_dict = {}
        for unit in units:
            if "#" not in unit:
                raise ValueError(f"Invalid unit format: {unit}. Expected format is 'Unit#Count'.")
            name, number = unit.split("#", 1)
            if name not in self.valid_units:
                raise ValueError(f"Invalid unit: {name}. Valid units are: {', '.join(self.valid_units)}.")
            if not number.isdigit():
                raise ValueError(f"Invalid count for unit {name}: {number}. Count must be a positive integer.")
            result_dict[name] = int(number)
        return result_dict
    
    def battle_outcome(self,my_class:str, my_count:int, opp_class:str, opp_count:int)->str:
        # Check if my unit has advantage
        effective_my_count = my_count
        if opp_class in self.advantage_mapper.get(my_class, []):
            effective_my_count = my_count * 2

        if effective_my_count > opp_count:
            return "Win"
        elif effective_my_count == opp_count:
            return "Draw"
        else:
            return "Loss"
    


    
if __name__ == "__main__":
    user_clan = "Militia#30;FootArcher#20;LightCavalry#1000;Spearmen#10;HeavyCavalry#120"
    opponent_clan = "Militia#10;Spearmen#100;FootArcher#1000;LightCavalry#120;CavalryArcher#100"
    win_combination = AgeOfWar().generate_win_combination_oops_concept(user_clan, opponent_clan)
    print("Winning Arrangement:",win_combination)
