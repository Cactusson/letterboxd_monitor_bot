from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(primary_key=True)
    follows: Mapped[list["Follow"]] = relationship(back_populates="user_rel")


class Account(Base):
    __tablename__ = "accounts"

    name: Mapped[str] = mapped_column(primary_key=True)
    last_log: Mapped[str]
    follows: Mapped[list["Follow"]] = relationship(back_populates="account_rel")


class Follow(Base):
    __tablename__ = "follows"

    id: Mapped[int] = mapped_column(primary_key=True)
    user: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    user_rel: Mapped["User"] = relationship(back_populates="follows")
    account: Mapped[str] = mapped_column(
        ForeignKey("accounts.name", ondelete="CASCADE")
    )
    account_rel: Mapped["Account"] = relationship(back_populates="follows")
