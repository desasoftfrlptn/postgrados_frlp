# Define el modelo de persistencia de los seminarios.

import uuid

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    ForeignKey,
    String,
    Float,
    Integer,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID

from src.compartido.conexion import Base


class SeminarioORM(Base):
    __tablename__ = "seminarios"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    nombre = Column(
        String(200),
        nullable=False,
    )

    carrera_id = Column(
        UUID(as_uuid=True),
        ForeignKey(
            "carreras.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    docente_id = Column(
        UUID(as_uuid=True),
        ForeignKey(
            "usuarios.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    fecha_inicio = Column(
        Date,
        nullable=False,
    )

    fecha_fin = Column(
        Date,
        nullable=False,
    )

    activo = Column(
        Boolean,
        nullable=False,
        default=True,
    )

class InscripcionSeminarioORM(Base):
    __tablename__ = "inscripciones_seminario"
    __table_args__ = (
        UniqueConstraint(
            "seminario_id",
            "legajo_id",
            name="uq_inscripcion_seminario_legajo",
        ),
    )

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4, 
    )

    legajo_id = Column(
        UUID(as_uuid=True),
        ForeignKey("legajos.id", ondelete="CASCADE"),
        nullable=False
    )

    seminario_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seminarios.id", ondelete="CASCADE"), 
        nullable=False
    )

    nota_final = Column(
        Float,nullable=True
    )

    asistencias = Column(
        Integer, 
        nullable=False, 
        default=0

    )

    total_clases = Column(
        Integer, 
        nullable=False, 
        default=0
    )

    estado = Column(
        String(30), 
        nullable=False, 
        default="CURSANDO"
    )   

class AsistenciaClaseORM(Base):
    __tablename__ = "asistencias_clase"
    __table_args__ = (
        UniqueConstraint(
            "seminario_id",
            "legajo_id",
            "fecha",
            name="uq_asistencia_seminario_legajo_fecha",
        ),
    )

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    seminario_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seminarios.id", ondelete="CASCADE"),
        nullable=False,
    )

    legajo_id = Column(
        UUID(as_uuid=True),
        ForeignKey("legajos.id", ondelete="CASCADE"),
        nullable=False,
    )

    fecha = Column(
        Date,
        nullable=False,
    )

    presente = Column(
        Boolean,
        nullable=False,
        default=False,
    )