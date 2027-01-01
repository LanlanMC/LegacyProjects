import abc
import time
from typing import Union


class BaseEase(metaclass=abc.ABCMeta):
    """所有缓动函数的基类"""

    def __init__(self, b: Union[int, float], c: Union[int, float], d: Union[int, float]):
        """
        :param b: 动画的起点。
        :param c: 从起点到终点的差值。
        :param d: 完成动画所需的时间, 以毫秒计。
        """
        self.begin = time.time()
        self.b = b
        self.c = c
        self.d = d / 1000

    @property
    def t(self) -> float:
        """距离动画开始过去的时间"""
        return time.time() - self.begin

    @t.setter
    def t(self, __fset):
        self.begin = time.time() - __fset

    @abc.abstractmethod
    def updatein(self) -> float: ...

    @abc.abstractmethod
    def updateout(self) -> float: ...

    @abc.abstractmethod
    def updateinout(self) -> float: ...


class Back(BaseEase):
    """后撤"""

    def __init__(self, b, c, d, s: int = 1.70158):
        """
        :param b: 动画的起点。
        :param c: 从起点到终点的差值。
        :param d: 完成动画所需的时间, 以秒计。
        """
        super().__init__(b, c, d)

        self.s = s

    def updatein(self) -> float:
        return self.c * (self.t / self.d) ** 2 * ((self.s + 1) * (self.t / self.d) - self.s) + self.b

    def updateout(self) -> float:
        return self.c * ((self.t / self.d - 1) ** 2 * ((self.s + 1) * (self.t / self.d - 1) + self.s) + 1) + self.b

    def updateinout(self) -> float:
        t = self.t / (self.d / 2)
        if t < 1:
            return self.c / 2 * (t * t * (((self.s * 1.525) + 1) * t - self.s * 1.525)) + self.b
        return self.c / 2 * ((t - 2) ** 2 * (((self.s * 1.525) + 1) * (t - 2) + self.s * 1.525) + 2) + self.b


class Linear(BaseEase):
    """线性"""

    def updatein(self) -> float:
        return self.c * self.t / self.d + self.b

    def updateout(self) -> float:
        return -self.c * self.t / self.d + self.b

    def updateinout(self) -> float:
        raise NotImplemented("Linear ease does not support updateinout")

