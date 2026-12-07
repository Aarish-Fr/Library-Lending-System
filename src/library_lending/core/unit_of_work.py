# this file is an interface (blueprint) which other specific unitofwork classes with use

from abc import ABC, abstractmethod

class AbstractUnitOfWork (ABC):
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # only rollback if an exception occured inside the with block
        if exc_type is not None:
            self.rollback()

    @abstractmethod
    def commit(self):
        raise NotImplementedError

    @abstractmethod
    def rollback(self):
        raise NotImplementedError