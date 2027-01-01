# -- coding:utf8 --
"""Animations of UI components."""
import abc
import math
import time
from typing import overload, Union, Tuple, Optional

__all__ = ['Linear', 'Cubic', 'Quadratic', 'Quartic', 'Quintic',
           'Sinusoidal', 'Exponential', 'Circular', 'Back',
           'Bounce', 'Elastic', 'Bezier']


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


class Linear(BaseEase):
    """线性"""

    def updatein(self) -> float:
        return self.c * self.t / self.d + self.b

    def updateout(self) -> float:
        return -self.c * self.t / self.d + self.b

    def updateinout(self) -> float:
        raise NotImplemented("Linear ease does not support updateinout")


class Quadratic(BaseEase):
    """二次"""

    def updatein(self) -> float:
        return self.c * self.t ** 2 / self.d ** 2 + self.b

    def updateout(self) -> float:
        return -self.c * (self.t / self.d) * (self.t - 2) + self.b

    def updateinout(self) -> float:
        a = self.t / (self.d / 2)
        if a < 1:
            return self.c / 2 * a ** 2 + self.b
        a -= 1
        return -self.c / 2 * (a * (a - 2) - 1) + self.b


class Cubic(BaseEase):
    """立方"""

    def updatein(self) -> float:
        return self.c * (self.t / self.d) ** 3 + self.b

    def updateout(self) -> float:
        return self.c * ((self.t / self.d - 1) ** 3 + 1) + self.b

    def updateinout(self) -> float:
        t = self.t / (self.d / 2)
        if t < 1:
            return self.c / 2 * t ** 3 + self.b
        return self.c / 2 * ((t - 2) ** 3 + 2) + self.b


class Quartic(BaseEase):
    """四次方"""

    def updatein(self) -> float:
        return self.c * (self.t / self.d) ** 4 + self.b

    def updateout(self) -> float:
        return -self.c * ((self.t / self.d - 1) ** 4 - 1) + self.b

    def updateinout(self) -> float:
        if (t := self.t / (self.d / 2)) < 1:
            return self.c / 2 * t ** 4 + self.b
        t -= 2
        return -self.c / 2 * (t ** 4 - 2) + self.b


class Quintic(BaseEase):
    """五次方"""

    def updatein(self) -> float:
        return self.c * (self.t / self.d) ** 5 + self.b

    def updateout(self) -> float:
        return self.c * ((self.t / self.d - 1) ** 5 + 1) + self.b

    def updateinout(self) -> float:
        t = (self.t / (self.d / 2))
        if t < 1:
            return self.c / 2 * t ** 5 + self.b
        return self.c / 2 * ((t - 2) ** 5 + 2) + self.b


class Sinusoidal(BaseEase):
    """正弦"""

    def updatein(self) -> float:
        return -self.c * math.cos(self.t / self.d * (math.pi / 2)) + self.c + self.b

    def updateout(self) -> float:
        return self.c * math.sin(self.t / self.d * (math.pi / 2)) + self.b

    def updateinout(self) -> float:
        return -self.c / 2 * (math.cos(math.pi * self.t / self.d) - 1) + self.b


class Exponential(BaseEase):
    """指数"""

    def updatein(self) -> float:
        return self.b if self.t == 0 else self.c * pow(2, 10 * (self.t / self.d - 1)) + self.b

    def updateout(self) -> float:
        return self.b + self.c if self.t == self.d else self.c * (-pow(2, -10 * self.t / self.d) + 1) + self.b

    def updateinout(self) -> float:
        if self.t == 0:
            return self.b
        if self.t == self.d:
            return self.b + self.c
        a = self.t / (self.d / 2)
        if a < 1:
            return self.c / 2 * pow(2, 10 * (a - 1)) + self.b
        return self.c / 2 * (-pow(2, -10 * (a - 1)) + 2) + self.b


class Circular(BaseEase):
    """圆形曲线"""

    def updatein(self) -> float:
        a = min(1., self.t / self.d)
        return -self.c * (math.sqrt(1 - a ** 2) - 1) + self.b

    def updateout(self) -> float:
        a = self.t / self.d - 1
        return self.c * math.sqrt(1 - a ** 2) + self.b

    def updateinout(self) -> float:
        a = self.t / (self.d / 2)
        if a < 1:
            return -self.c / 2 * (math.sqrt(1 - a ** 2) - 1) + self.b
        a -= 2
        return self.c / 2 * (math.sqrt(1 - a ** 2) + 1) + self.b


class Elastic(BaseEase):
    """指数衰减正弦曲线"""

    def updatein(self) -> float:
        a = self.c
        if self.t == 0:
            return self.b
        if (self.t / self.d) == 1:
            return self.b + self.c
        p = self.d * .3
        if a < abs(self.c):
            a = self.c
            s = p / 4
        else:
            s = p / math.tau * math.asin(self.c / a)
        return -(a * pow(2, 10 * (self.t / self.d - 1)) * math.sin(
            ((self.t / self.d - 1) * self.d - s) * math.tau / p)) + self.b

    def updateout(self) -> float:
        a = self.c
        if self.t == 0:
            return self.b
        if (self.t / self.d) == 1:
            return self.b + self.c
        p = self.d * .3
        if a < abs(self.c):
            a = self.c
            s = p / 4
        else:
            s = p / math.tau * math.asin(self.c / a)
        return a * pow(2, -10 * self.t / self.d) * math.sin((self.t - s) * math.tau / p) + self.c + self.b

    def updateinout(self) -> float:
        a = self.c
        if self.t == 0:
            return self.b
        t = self.t / (self.d / 2)
        if t == 2:
            return self.b + self.c
        p = self.d * .45
        if a < abs(self.c):
            a = self.c
            s = p / 4
        else:
            s = p / math.tau * math.asin(self.c / a)
        if t < 1:
            return -0.5 * (a * pow(2, 10 * (t - 1)) * math.sin(((t - 1) * self.d - s) * math.tau / p)) + self.b
        return a * pow(2, -10 * (t - 1)) * math.sin(((t - 1) * self.d - s) * math.tau / p) / 2 + self.c + self.b


class Back(BaseEase):
    """后撤"""

    def __init__(self, b, c, d):
        """
        :param b: 动画的起点。
        :param c: 从起点到终点的差值。
        :param d: 完成动画所需的时间, 以秒计。
        """
        super().__init__(b, c, d)

        self.s = 1.70158

    def updatein(self) -> float:
        return self.c * (self.t / self.d) ** 2 * ((self.s + 1) * (self.t / self.d) - self.s) + self.b

    def updateout(self) -> float:
        return self.c * ((self.t / self.d - 1) ** 2 * ((self.s + 1) * (self.t / self.d - 1) + self.s) + 1) + self.b

    def updateinout(self) -> float:
        t = self.t / (self.d / 2)
        if t < 1:
            return self.c / 2 * (t * t * (((self.s * 1.525) + 1) * t - self.s * 1.525)) + self.b
        return self.c / 2 * ((t - 2) ** 2 * (((self.s * 1.525) + 1) * (t - 2) + self.s * 1.525) + 2) + self.b


class Bounce(BaseEase):
    """弹跳"""

    def updatein(self) -> float:
        t = (self.d - self.t) / self.d
        if t < 0.36363636363636:
            return self.c - self.c * (7.5625 * t * t) + self.b
        elif t < (2 / 2.75):
            t -= 0.54545454545454
            return self.c - self.c * (7.5625 * t ** 2 + 0.75) + self.b
        elif t < (2.5 / 2.75):
            t -= 0.81818181818182
            return self.c - self.c * (7.5625 * t ** 2 + .9375) + self.b
        else:
            t -= 0.95454545454545
            return self.c - self.c * (7.5625 * t ** 2 + .984375) + self.b

    def updateout(self) -> float:
        t = self.t / self.d
        if t < 0.36363636363636:
            return self.c * (7.5625 * t * t) + self.b
        elif t < (2 / 2.75):
            t -= 0.54545454545454
            return self.c * (7.5625 * t ** 2 + 0.75) + self.b
        elif t < (2.5 / 2.75):
            t -= 0.81818181818182
            return self.c * (7.5625 * t ** 2 + .9375) + self.b
        else:
            t -= 0.95454545454545
            return self.c * (7.5625 * t ** 2 + .984375) + self.b

    def updateinout(self) -> float:
        if self.t < self.d / 2:
            t = (self.d - self.t * 2) / self.d
            if t < 0.36363636363636:
                return (self.c - self.c * (7.5625 * t * t)) * 0.5 + self.b
            elif t < (2 / 2.75):
                t -= 0.54545454545454
                return (self.c - self.c * (7.5625 * t ** 2 + 0.75)) * 0.5 + self.b
            elif t < (2.5 / 2.75):
                t -= 0.81818181818182
                return (self.c - self.c * (7.5625 * t ** 2 + .9375)) * 0.5 + self.b
            else:
                t -= 0.95454545454545
                return (self.c - self.c * (7.5625 * t ** 2 + .984375)) * 0.5 + self.b

        t = (self.t * 2 - self.d) / self.d
        if t < 0.36363636363636:
            return self.c * (7.5625 * t * t) * .5 + self.c * .5 + self.b
        elif t < (2 / 2.75):
            t -= 0.54545454545454
            return self.c * (7.5625 * t ** 2 + 0.75) * .5 + self.c * .5 + self.b
        elif t < (2.5 / 2.75):
            t -= 0.81818181818182
            return self.c * (7.5625 * t ** 2 + .9375) * .5 + self.c * .5 + self.b
        else:
            t -= 0.95454545454545
            return self.c * (7.5625 * t ** 2 + .984375) * .5 + self.c * .5 + self.b


class Bezier(BaseEase):
    """三阶贝塞尔曲线
    B(t)=(1-t)³P₀+3t(1-t)²P₁+3t²(1-t)P₂+t³P₃, t∈[0,1]

    P₀必为(0, 0), P₃必为(1, 1), 因为它们分别是动画的起点与终点
    """

    @overload
    def __init__(self, b, c, d, points):
        """
        :param points: 控制点
        :param b: 动画的起点。
        :param c: 从起点到终点的差值。
        :param d: 完成动画所需的时间, 以毫秒计。
        """
        ...

    @overload
    def __init__(self, b, c, d, p1, p2):
        """
        :param p1: 第一控制点
        :param p2: 第二控制点
        :param b: 动画的起点。
        :param c: 从起点到终点的差值。
        :param d: 完成动画所需的时间, 以毫秒计。
        """
        ...

    def __init__(self, b, c, d, p1, p2: Optional[Tuple[int, int]] = None):
        """
        :param p1: 第一控制点
        :param p2: 第二控制点
        :param b: 动画的起点。
        :param c: 从起点到终点的差值。
        :param d: 完成动画所需的时间, 以毫秒计。
        """
        super().__init__(b, c, d)

        if p2 is not None:
            self.x1, self.y1 = p1
            self.x2, self.y2 = p2
        else:
            self.x1, self.y1, self.x2, self.y2 = p1

    def _update(self) -> float:
        t = min(1., self.t / self.d)

        a = 3 * (self.x1 - self.x2)
        p = (-81 * self.x1 * (self.x2 - 2 * self.x1) / (2 * (a + 1) ** 2) - 27 * t / (6 * (self.x1 - self.x2) + 2) + (
                -3 * (2 * self.x1 + self.x2)) ** 3 / (a + 1) ** 3 + (
                     -4 * (-9 * self.x1 / (a + 1) + (-3 * (2 * self.x1 + self.x2)) ** 2 / (a + 1) ** 2) ** 3 + (
                     -27 * self.x1 * (-3 * (2 * self.x1 + self.x2)) / (a + 1) ** 2 - 27 * t / (a + 1) + 2 * (
                     -3 * (2 * self.x1 + self.x2)) ** 3 / (a + 1) ** 3) ** 2) ** .5 / 2) ** (1 / 3)
        x = ((6 * self.x1 - 3 * self.x2) / (3 * a + 3) + (
                9 * self.x1 / (a + 1) - (6 * self.x1 - 3 * self.x2) ** 2 / (a + 1) ** 2) / (
                     3 * p) - p / 3)
        return x * self.c + self.b

    updatein = updateout = updateinout = _update
