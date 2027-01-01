# -*- coding: utf-8 -*-
import random as rand
from probabilities import *


def simulate_probability(probability: float) -> bool:
    """模拟一次概率为 ``probability`` 的事件是否发生
    :param probability: 事件发生的概率，介于0至1之间
    """
    r = rand.random()
    return r <= probability


class CharacterWish:
    def __init__(self):
        self.wishes = 0

        self.orange = 0
        self.purple = 0
        self.blue = 0

        self.orange_up = 0
        self.purple_up = 0

        self.last_orange = 0
        self.last_purple = 0

        self.last_orange_no_up = False
        self.last_purple_no_up = False

    def __str__(self):
        stats = self.get_stats()
        string = (f"第{stats['wishes']}抽, 五星: {stats['orange_up']} ({stats['orange_up_ratio_all']*100:.5f}%) / "
                  f"{stats['orange']} ({stats['orange_ratio']*100:.5f}%), 四星: {stats['purple_up']}"
                  f" ({stats['purple_up_ratio_all']*100:.5f}%) / {stats['purple']} ({stats['purple_ratio']*100:.5f}%), "
                  f"三星: {stats['blue']} ({stats['blue_ratio']*100:.4f}%)"
                  f" , 五星UP: {stats['orange_up_ratio']*100:.3f}%, 四星UP: {stats['purple_up_ratio']*100:.3f}%")
        return string

    def get_stats(self):
        return {
            "wishes": self.wishes,

            "orange_up": self.orange_up,
            "orange": self.orange,
            "orange_ratio": self.orange/self.wishes if self.wishes else 0.,
            "orange_up_ratio": self.orange_up/self.orange if self.orange else 0.,
            "orange_up_ratio_all": self.orange_up/self.wishes if self.wishes else 0.,

            "purple_up": self.purple_up,
            "purple": self.purple,
            "purple_ratio": self.purple/self.wishes if self.wishes else 0.,
            "purple_up_ratio": self.purple_up/self.purple if self.purple else 0.,
            "purple_up_ratio_all": self.purple_up/self.wishes if self.wishes else 0.,

            "blue": self.blue,
            "blue_ratio": self.blue/self.wishes if self.wishes else 0.,
        }

    def wish(self):
        self._wish_star()

        self.wishes += 1

    @staticmethod
    def __5prob_func__(wishes: int) -> float:
        """五星祈愿概率密度函数"""
        if wishes <= 73:
            return CHARACTER_ORANGE
        if wishes <= 89:
            return min(1., CHARACTER_ORANGE + 10*CHARACTER_ORANGE*(wishes - 73))
        return 1.

    @staticmethod
    def __4prob_func__(wishes: int) -> float:
        """四星祈愿概率密度函数"""
        if wishes <= 7:
            return CHARACTER_PURPLE
        return min(1., CHARACTER_PURPLE + 10*CHARACTER_PURPLE*(wishes - 8))

    def _wish_star(self):
        if simulate_probability(self.__5prob_func__(self.last_orange)) or self.last_orange >= 90:  # 5-Star
            self.orange += 1
            if simulate_probability(0.5) or self.last_orange_no_up:  # UP
                self.orange_up += 1
                self.last_orange_no_up = False
            else:
                self.last_orange_no_up = True

            self.last_orange = 0
            self.last_purple += 1

        elif simulate_probability(self.__4prob_func__(self.last_purple)) or self.last_purple >= 10:  # 4-Star
            self.purple += 1
            if simulate_probability(0.5) or self.last_purple_no_up:  # UP
                self.purple_up += 1
                self.last_purple_no_up = False
            else:
                self.last_purple_no_up = True

            self.last_orange += 1
            self.last_purple = 0

        else:  # 3-Star
            self.blue += 1
            self.last_orange += 1
            self.last_purple += 1


if __name__ == '__main__':
    pool = CharacterWish()
    for i in range(0, 20_000_000, 20000):
        [pool.wish() for _ in range(20000)]
        print(pool, end="\r")
    print()
