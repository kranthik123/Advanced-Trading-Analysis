import pandas as pd
from abc import ABC, abstractmethod

class BaseIndicator(ABC):
    @abstractmethod
    def calculate(self, data: pd.DataFrame) -> pd.DataFrame:
        pass
