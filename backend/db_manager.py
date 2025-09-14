"""
Database manager using SQLAlchemy.

Features:
- Works with SQLite by default, but can be used with SQL Server and other databases by changing the connection URL.
- Provides simple CRUD (Create, Read, Update, Delete) operations, bulk insert, raw SQL execution, and a transaction context manager.
- Example Url model included for a URL shortener use case.

How to use:
1. Import the manager and models:
    from db_manager import DatabaseManager, Base, Url
2. Create a DatabaseManager instance (optionally pass a SQLAlchemy URL for another DB):
    db = DatabaseManager()
3. Create tables:
    db.create_all()
4. Add a new URL:
    u = Url(original_url="https://example.com", short_code="abc")
    db.add(u)
5. Query, update, delete, or run raw SQL as needed:
    db.get(Url, 1)
    db.filter_all(Url, short_code="abc")
    db.update(Url, {"short_code": "abc"}, {"clicks": 1})
    db.delete(Url, short_code="abc")
    db.execute_raw("SELECT * FROM urls WHERE id=:id", {"id": 1})

All operations are wrapped in a transaction and are safe for use in most applications.
"""
from typing import Any, Callable, Dict, Iterable, List, Optional
from contextlib import contextmanager
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import scoped_session, sessionmaker, Session, Query

# Base class for all models
Base = declarative_base()

class Url(Base):
    """
    Example model for a URL shortener.
    Fields:
        - id: Primary key
        - original_url: The original long URL
        - short_code: The unique short code (nullable at first, set after insert)
        - created_at: Timestamp of creation
        - clicks: Number of times the short URL was used
    """
    __tablename__ = "urls"
    id = Column(Integer, primary_key=True, autoincrement=True)
    original_url = Column(Text, nullable=False)
    short_code = Column(String(64), unique=True, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    clicks = Column(Integer, default=0)
    def __repr__(self) -> str:
        return f"<Url id={self.id} short_code={self.short_code} original_url={self.original_url!r}>"

class DatabaseManager:
    """
    High-level DB manager wrapper around SQLAlchemy.
    - Default connection: sqlite:///./data.db (relative to working directory)
    - For SQL Server, provide a SQLAlchemy URL such as:
      mssql+pyodbc://user:pass@dsn?driver=ODBC+Driver+17+for+SQL+Server
    - All methods are DB-agnostic and safe for most use cases.
    """
    def __init__(self, url: Optional[str] = None, echo: bool = False):
        """
        Initialize the database manager.
        :param url: SQLAlchemy connection URL (default: SQLite file)
        :param echo: If True, SQLAlchemy will log all SQL statements
        """
        if url is None:
            url = "sqlite:///./data.db"
        self.engine = create_engine(url, echo=echo, future=True, pool_pre_ping=True)
        self.SessionFactory = scoped_session(sessionmaker(bind=self.engine, future=True))

    def create_all(self) -> None:
        """Create tables for all models that inherit from Base."""
        Base.metadata.create_all(self.engine)

    def drop_all(self) -> None:
        """Drop all tables. Use with caution!"""
        Base.metadata.drop_all(self.engine)

    @contextmanager
    def session_scope(self) -> Session:
        """
        Provide a transactional scope for a series of operations.
        Usage:
            with db.session_scope() as session:
                session.add(obj)
        Commits on success, rolls back on error.
        """
        session: Session = self.SessionFactory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def get_url_as_dict(self, short_code: str) -> Optional[Dict[str, Any]]:
        """
        Fetches a URL by short_code and returns its data as a dictionary
        to prevent session-related errors.
        """
        with self.session_scope() as session:
            url_obj = session.query(Url).filter_by(short_code=short_code).first()
            if url_obj:
                # Eagerly load all attributes and convert to a dictionary
                session.expunge(url_obj) # Detach from session
                return {
                    "id": url_obj.id,
                    "original_url": url_obj.original_url,
                    "short_code": url_obj.short_code,
                    "clicks": url_obj.clicks,
                    "created_at": url_obj.created_at
                }
            return None
        
    def find_by_original_url(self, original_url: str) -> Optional[Dict[str, Any]]:
        """
        Finds a URL by its original_url and returns it as a dictionary.
        """
        with self.session_scope() as session:
            url_obj = session.query(Url).filter_by(original_url=original_url).first()
            if url_obj:
                session.expunge(url_obj) # Detach to make it safe
                return {
                    "id": url_obj.id,
                    "original_url": url_obj.original_url,
                    "short_code": url_obj.short_code,
                    "clicks": url_obj.clicks,
                    "created_at": url_obj.created_at
                }
            return None

    def add(self, instance: Base, commit: bool = True) -> Base:
        """
        Add a single mapped instance. Returns the instance (with PK populated after commit).
        If commit is False, caller must commit via session_scope.
        """
        with self.session_scope() as session:
            session.add(instance)
            if not commit:
                session.flush()
            return instance

    def bulk_insert(self, instances: Iterable[Base], commit: bool = True) -> None:
        """
        Insert many instances efficiently.
        """
        with self.session_scope() as session:
            session.bulk_save_objects(list(instances))
            if not commit:
                session.flush()

    def get(self, model: Base, id_: Any) -> Optional[Base]:
        """
        Get a row by primary key.
        :param model: The model class
        :param id_: The primary key value
        :return: The instance or None
        """
        with self.session_scope() as session:
            return session.get(model, id_)

    def filter_all(self, model: Base, **filters) -> List[Base]:
        """
        Return list of model instances that match filter kwargs (uses filter_by).
        :param model: The model class
        :param filters: Keyword arguments for filtering
        :return: List of matching instances
        """
        with self.session_scope() as session:
            qry: Query = session.query(model).filter_by(**filters)
            return qry.all()

    def query(self, query_fn: Callable[[Session], Any]) -> Any:
        """
        Run a custom function that receives a Session and returns anything.
        Allows callers to run arbitrary queries while keeping session management centralized.
        Example:
            def q(s):
                return s.query(Url).filter(Url.clicks > 0).order_by(Url.clicks.desc()).limit(10).all()
            results = db.query(q)
        """
        with self.session_scope() as session:
            return query_fn(session)

    def update(self, model: Base, filters: Dict[str, Any], values: Dict[str, Any]) -> int:
        """
        Update rows matching filters with given values. Returns number of rows updated.
        :param model: The model class
        :param filters: Dict of filter conditions
        :param values: Dict of values to update
        :return: Number of rows updated
        """
        with self.session_scope() as session:
            try:
                result = session.query(model).filter_by(**filters).update(values, synchronize_session=False)
                return int(result)
            except SQLAlchemyError:
                session.rollback()
                raise

    def delete(self, model: Base, **filters) -> int:
        """
        Delete rows matching filters. Returns number of rows deleted.
        :param model: The model class
        :param filters: Keyword arguments for filtering
        :return: Number of rows deleted
        """
        with self.session_scope() as session:
            try:
                result = session.query(model).filter_by(**filters).delete(synchronize_session=False)
                return int(result)
            except SQLAlchemyError:
                session.rollback()
                raise

    def execute_raw(self, sql: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """
        Execute raw SQL and return a Result. Use for DB-specific operations.
        Note: when moving to SQL Server, prefer parameterized queries and use the driver-specific param style.
        :param sql: The SQL statement
        :param params: Dict of parameters for the SQL statement
        :return: Query result or row count
        """
        with self.session_scope() as session:
            result = session.execute(sql, params or {})
            try:
                return result.fetchall()
            except Exception:
                return result.rowcount

if __name__ == "__main__":
    # Example usage
    db = DatabaseManager()
    db.create_all()
    u = Url(original_url="https://www.example.com/long/path", short_code="ex1")
    db.add(u)
    print("Inserted:", db.get(Url, u.id))
    print("Query by short_code:", db.filter_all(Url, short_code="ex1"))
    updated = db.update(Url, {"short_code": "ex1"}, {"clicks": 5})
    print("Updated rows:", updated)
    rows = db.execute_raw("SELECT id, short_code, clicks FROM urls WHERE clicks >= :min_clicks", {"min_clicks": 0})
    print("Raw rows:", rows)
