"""initial migration

Revision ID: 001
Revises: 
Create Date: 2023-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column
from datetime import datetime

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Создаем таблицу users
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('registration_date', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('is_verified_author', sa.Boolean(), nullable=True),
        sa.Column('avatar', sa.String(length=500), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)

    # Создаем таблицу news
    op.create_table('news',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('content', sa.JSON(), nullable=False),
        sa.Column('publication_date', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('author_id', sa.Integer(), nullable=False),
        sa.Column('cover_image', sa.String(length=500), nullable=True),
        sa.ForeignKeyConstraint(['author_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_news_id'), 'news', ['id'], unique=False)

    # Создаем таблицу comments
    op.create_table('comments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('news_id', sa.Integer(), nullable=False),
        sa.Column('author_id', sa.Integer(), nullable=False),
        sa.Column('publication_date', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['author_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['news_id'], ['news.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_comments_id'), 'comments', ['id'], unique=False)

    # Добавляем моковые данные
    users_table = table('users',
        column('name', sa.String),
        column('email', sa.String),
        column('is_verified_author', sa.Boolean),
        column('avatar', sa.String)
    )

    op.bulk_insert(users_table, [
        {'name': 'John Doe', 'email': 'john@example.com', 'is_verified_author': True, 'avatar': 'https://example.com/avatar1.jpg'},
        {'name': 'Jane Smith', 'email': 'jane@example.com', 'is_verified_author': False, 'avatar': 'https://example.com/avatar2.jpg'},
        {'name': 'Mike Johnson', 'email': 'mike@example.com', 'is_verified_author': True, 'avatar': 'https://example.com/avatar3.jpg'},
    ])

    news_table = table('news',
        column('title', sa.String),
        column('content', sa.JSON),
        column('author_id', sa.Integer),
        column('cover_image', sa.String)
    )

    op.bulk_insert(news_table, [
        {'title': 'First News', 'content': {'blocks': [{'type': 'paragraph', 'data': {'text': 'This is first news content'}}]}, 'author_id': 1, 'cover_image': 'https://example.com/cover1.jpg'},
        {'title': 'Technology Update', 'content': {'blocks': [{'type': 'paragraph', 'data': {'text': 'Latest tech news'}}]}, 'author_id': 3, 'cover_image': 'https://example.com/cover2.jpg'},
    ])

    comments_table = table('comments',
        column('text', sa.Text),
        column('news_id', sa.Integer),
        column('author_id', sa.Integer)
    )

    op.bulk_insert(comments_table, [
        {'text': 'Great article!', 'news_id': 1, 'author_id': 2},
        {'text': 'Thanks for sharing', 'news_id': 1, 'author_id': 3},
        {'text': 'Very informative', 'news_id': 2, 'author_id': 1},
    ])


def downgrade() -> None:
    op.drop_table('comments')
    op.drop_table('news')
    op.drop_table('users')