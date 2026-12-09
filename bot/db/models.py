# bot/db/models.py

from datetime import datetime
from typing import Optional
from sqlalchemy import BigInteger, String, ForeignKey, text, TIMESTAMP, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    language_code: Mapped[str] = mapped_column(String(10), default='uz')
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=text("TIMEZONE('utc', now())"))
    job_posts: Mapped[list["JobPost"]] = relationship(back_populates="user")

class JobPost(Base):
    __tablename__ = 'job_posts'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))

    # Core job details
    title: Mapped[Optional[str]]
    company: Mapped[Optional[str]]
    location: Mapped[Optional[str]]
    description: Mapped[Optional[str]]
    contact: Mapped[Optional[str]]
    is_remote: Mapped[Optional[bool]]

    status: Mapped[str] = mapped_column(String(50), default='draft', index=True)
    duration_days: Mapped[Optional[int]]
    wants_pin: Mapped[bool] = mapped_column(Boolean, default=False) # Changed to Boolean for clarity

    # Payment & publishing info
    price_total: Mapped[Optional[int]]
    price_currency: Mapped[Optional[str]] = mapped_column(String(10), default='UZS')
    payment_memo: Mapped[Optional[str]] = mapped_column(String(20), unique=True, index=True) # Added index
    channel_message_id: Mapped[Optional[int]]

    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=text("TIMEZONE('utc', now())"))
    published_at: Mapped[Optional[datetime]] = mapped_column(TIMESTAMP(timezone=True))
    expires_at: Mapped[Optional[datetime]] = mapped_column(TIMESTAMP(timezone=True))

    user: Mapped["User"] = relationship(back_populates="job_posts")