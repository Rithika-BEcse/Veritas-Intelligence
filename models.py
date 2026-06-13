from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON, TIMESTAMP, TEXT, TEXT, BOOLEAN, INTEGER,
    Column, ForeignKey, func, text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import Mapped, mapped_column, relationship, declarative_base
from sqlalchemy.sql import sqltypes

Base = declarative_base()

class Company(Base):
    __tablename__ = 'companies'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(TEXT, nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    is_active: Mapped[bool] = mapped_column(BOOLEAN, nullable=False, default=True)
    tier: Mapped[str] = mapped_column(TEXT, nullable=False, default='standard')
    embedding_token_allowance: Mapped[int] = mapped_column(INTEGER, nullable=False, default=1000000)

    users: Mapped[list[User]] = relationship('User', back_populates='company', cascade='all, delete-orphan')
    documents: Mapped[list[Document]] = relationship('Document', back_populates='company', cascade='all, delete-orphan')


class User(Base):
    __tablename__ = 'users'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    email: Mapped[str] = mapped_column(TEXT, nullable=False, unique=True)
    full_name: Mapped[str] = mapped_column(TEXT, nullable=False)
    role: Mapped[str] = mapped_column(TEXT, nullable=False, default='member')
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, server_default=func.now())
    last_seen_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    company: Mapped[Company] = relationship('Company', back_populates='users')
    documents: Mapped[list[Document]] = relationship('Document', back_populates='owner', cascade='all, delete-orphan')


class Document(Base):
    __tablename__ = 'documents'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    owner_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='SET NULL'), nullable=False)
    name: Mapped[str] = mapped_column(TEXT, nullable=False)
    source_url: Mapped[str] = mapped_column(TEXT, nullable=False)
    version: Mapped[int] = mapped_column(INTEGER, nullable=False, default=1)
    checksum: Mapped[str | None] = mapped_column(TEXT, nullable=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    is_active: Mapped[bool] = mapped_column(BOOLEAN, nullable=False, default=True)

    company: Mapped[Company] = relationship('Company', back_populates='documents')
    owner: Mapped[User] = relationship('User', back_populates='documents')
    chunks: Mapped[list[DocumentChunk]] = relationship('DocumentChunk', back_populates='document', cascade='all, delete-orphan')


class DocumentChunk(Base):
    __tablename__ = 'document_chunks'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('documents.id', ondelete='CASCADE'), nullable=False)
    chunk_index: Mapped[int] = mapped_column(INTEGER, nullable=False)
    parent_block_index: Mapped[int] = mapped_column(INTEGER, nullable=False)
    text_content: Mapped[str] = mapped_column(TEXT, nullable=False)
    token_count: Mapped[int] = mapped_column(INTEGER, nullable=False)
    embedding: Mapped[Any] = mapped_column(sqltypes.ARRAY(sqltypes.FLOAT), nullable=False)
    lineage_hash: Mapped[str] = mapped_column(TEXT, nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    document: Mapped[Document] = relationship('Document', back_populates='chunks')


class EntityGraphNode(Base):
    __tablename__ = 'entity_graph_nodes'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('documents.id', ondelete='SET NULL'), nullable=True)
    node_type: Mapped[str] = mapped_column(TEXT, nullable=False)
    node_key: Mapped[str] = mapped_column(TEXT, nullable=False)
    node_metadata: Mapped[dict[str, Any]] = mapped_column('metadata', JSON, nullable=False, server_default=text("'{}'"))
    lineage_hash: Mapped[str] = mapped_column(TEXT, nullable=False)
    embedding: Mapped[Any | None] = mapped_column(sqltypes.ARRAY(sqltypes.FLOAT), nullable=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    outgoing_edges: Mapped[list[EntityGraphEdge]] = relationship('EntityGraphEdge', back_populates='source_node', foreign_keys='EntityGraphEdge.source_node_id', cascade='all, delete-orphan')
    incoming_edges: Mapped[list[EntityGraphEdge]] = relationship('EntityGraphEdge', back_populates='target_node', foreign_keys='EntityGraphEdge.target_node_id')


class EntityGraphEdge(Base):
    __tablename__ = 'entity_graph_edges'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    source_node_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('entity_graph_nodes.id', ondelete='CASCADE'), nullable=False)
    target_node_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('entity_graph_nodes.id', ondelete='CASCADE'), nullable=False)
    relationship_type: Mapped[str] = mapped_column(TEXT, nullable=False)
    lineage_hash: Mapped[str] = mapped_column(TEXT, nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)

    source_node: Mapped[EntityGraphNode] = relationship('EntityGraphNode', back_populates='outgoing_edges', foreign_keys=[source_node_id])
    target_node: Mapped[EntityGraphNode] = relationship('EntityGraphNode', back_populates='incoming_edges', foreign_keys=[target_node_id])


class AnalyticsMetric(Base):
    __tablename__ = 'analytics_metrics'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('documents.id', ondelete='SET NULL'), nullable=True)
    metric_type: Mapped[str] = mapped_column(TEXT, nullable=False)
    score: Mapped[float] = mapped_column(sqltypes.FLOAT, nullable=False)
    detail: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, server_default=text("'{}'"))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
