from sqlalchemy.orm import Session
from app.models.blog import Blog
from app.schemas.blog import BlogCreate, BlogUpdate


def get_all_blogs(db: Session):
    return db.query(Blog).order_by(Blog.id).all()


def get_blog(db: Session, blog_id: int):
    return db.query(Blog).filter(Blog.id == blog_id).first()


def create_blog(db: Session, blog_data: BlogCreate):
    new_blog = Blog(title=blog_data.title, content=blog_data.content)
    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)
    return new_blog


def update_blog(db: Session, blog_id: int, blog_data: BlogUpdate):
    blog = get_blog(db, blog_id)
    if not blog:
        return None
    if blog_data.title is not None:
        blog.title = blog_data.title
    if blog_data.content is not None:
        blog.content = blog_data.content
    db.commit()
    db.refresh(blog)
    return blog


def delete_blog(db: Session, blog_id: int):
    blog = get_blog(db, blog_id)
    if not blog:
        return None
    db.delete(blog)
    db.commit()
    return blog
