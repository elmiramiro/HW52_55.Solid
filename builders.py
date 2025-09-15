from __future__ import annotations
from typing import Dict
from models import HotDog

class HotDogBuilder:
    """Builder: по шагам собираем хот-дог."""
    def __init__(self, name="Кастомный хот-дог"):
        self._name = name
        self._components: Dict[str, float] = {}

    def set_name(self, name: str) -> 'HotDogBuilder':
        self._name = name or self._name
        return self

    def add(self, ingredient: str, qty: float = 1.0) -> 'HotDogBuilder':
        self._components[ingredient] = self._components.get(ingredient, 0.0) + qty
        return self

    def build(self) -> HotDog:
        if not self._components:
            raise ValueError("Добавьте хотя бы один компонент.")
        return HotDog(self._name, dict(self._components), base_markup=1.0)

class HotDogFactory:
    """Factory: стандартные рецепты."""
    @staticmethod
    def classic() -> HotDog:
        return (HotDogBuilder("Классик")
                .add("булочка", 1).add("сосиска", 1)
                .add("кетчуп", 1).add("горчица", 1).build())

    @staticmethod
    def chili() -> HotDog:
        return (HotDogBuilder("Чили-дог")
                .add("булочка", 1).add("сосиска", 1)
                .add("чили", 20).add("лук сладкий", 15)
                .add("кетчуп", 1).build())

    @staticmethod
    def jalapeno() -> HotDog:
        return (HotDogBuilder("Халапеньо-дог")
                .add("булочка", 1).add("сосиска", 1)
                .add("халапеньо", 10).add("майонез", 1)
                .add("огурец солёный", 20).build())
