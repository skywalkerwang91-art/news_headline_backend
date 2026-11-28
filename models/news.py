from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
from datetime import datetime
from sqlalchemy import DateTime, Index

from sqlalchemy import Column,Integer,String

class Base(DeclarativeBase):
    created_at:Mapped[datetime]=mapped_column(
        DateTime,
        default=datetime.now,
        comment="创建时间"
    )
    updated_at:Mapped[datetime]=mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )
class Category(Base):
    __tablename__="news_category"
    id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True,comment="分类ID")
    name:Mapped[str]=mapped_column(String(100),unique=True,nullable=False,comment="分类名称")
    sort_order:Mapped[int]=mapped_column(Integer,default=0,nullable=False,comment="分类排序")
    
class News(Base):
    __tablename__="news"
    __table_args__ = (
        Index('idx_category_id', 'category_id'),
        Index('idx_publish_time', 'publish_time'),
    )
    id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True,comment="新闻ID")
    title:Mapped[str]=mapped_column(String(200),nullable=False,comment="新闻标题")
    description:Mapped[str]=mapped_column(String(500),nullable=True,comment="新闻简介")
    content:Mapped[str]=mapped_column(String(2000),nullable=False,comment="新闻内容")
    category_id:Mapped[int]=mapped_column(Integer,nullable=False,comment="分类ID")
    image:Mapped[str]=mapped_column(String(500),nullable=True,comment="新闻图片URL")
    author:Mapped[str]=mapped_column(String(100),nullable=True,comment="新闻作者")
    views:Mapped[int]=mapped_column(Integer,default=0,nullable=False,comment="浏览量")
    publish_time:Mapped[datetime]=mapped_column(DateTime,default=datetime.now,nullable=False,comment="发布时间")