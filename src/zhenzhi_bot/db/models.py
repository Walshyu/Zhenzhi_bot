"""SQLAlchemy 2.x declarative models."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from zhenzhi_bot.constants import ChatType, SubmissionAction, SubmissionStatus


class Base(DeclarativeBase):
    """Declarative base."""


class Chat(Base):
    __tablename__ = "chat"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tg_chat_id: Mapped[int | None] = mapped_column(BigInteger, unique=True, nullable=True)
    username: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    chat_type: Mapped[ChatType] = mapped_column(
        Enum(ChatType, native_enum=False, length=16), nullable=False
    )
    member_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    invite_link: Mapped[str | None] = mapped_column(String(255), nullable=True)
    submitter_user_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    status: Mapped[SubmissionStatus] = mapped_column(
        Enum(SubmissionStatus, native_enum=False, length=16),
        nullable=False,
        default=SubmissionStatus.PENDING,
    )
    language: Mapped[str] = mapped_column(String(8), default="zh")
    nsfw: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    search_blob: Mapped[str] = mapped_column(Text, default="", nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    tags: Mapped[list[Tag]] = relationship(
        secondary="chat_tag", back_populates="chats", lazy="selectin"
    )

    __table_args__ = (
        Index("ix_chat_search_blob", "search_blob"),
        Index("ix_chat_status_type", "status", "chat_type"),
    )


class Tag(Base):
    __tablename__ = "tag"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    name_zh: Mapped[str | None] = mapped_column(String(32), nullable=True)

    chats: Mapped[list[Chat]] = relationship(secondary="chat_tag", back_populates="tags")


class ChatTag(Base):
    __tablename__ = "chat_tag"

    chat_id: Mapped[int] = mapped_column(
        ForeignKey("chat.id", ondelete="CASCADE"), primary_key=True
    )
    tag_id: Mapped[int] = mapped_column(ForeignKey("tag.id", ondelete="CASCADE"), primary_key=True)


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tg_user_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True, nullable=False)
    username: Mapped[str | None] = mapped_column(String(64), nullable=True)
    first_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    is_banned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    submission_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class SubmissionLog(Base):
    __tablename__ = "submission_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chat.id", ondelete="CASCADE"), nullable=False)
    action: Mapped[SubmissionAction] = mapped_column(
        Enum(SubmissionAction, native_enum=False, length=16), nullable=False
    )
    actor_user_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        UniqueConstraint("chat_id", "action", "created_at", name="uq_submission_log_triple"),
    )
