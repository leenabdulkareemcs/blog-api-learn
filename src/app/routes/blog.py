from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.blog import BlogCreate, BlogUpdate, BlogResponse
from app.services.blog import (
    get_all_blogs,
    get_blog,
    create_blog,
    update_blog,
    delete_blog,
)

router = APIRouter()


@router.get("/blogs", response_model=List[BlogResponse])
def read_all_blogs(db: Session = Depends(get_db)):
    return get_all_blogs(db)


@router.get("/blogs/{blog_id}", response_model=BlogResponse)
def read_blog(blog_id: int, db: Session = Depends(get_db)):
    blog = get_blog(db, blog_id)
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    return blog


@router.post("/blogs", response_model=BlogResponse, status_code=201)
def add_blog(blog_data: BlogCreate, db: Session = Depends(get_db)):
    return create_blog(db, blog_data)


@router.put("/blogs/{blog_id}", response_model=BlogResponse)
def edit_blog(blog_id: int, blog_data: BlogUpdate, db: Session = Depends(get_db)):
    blog = update_blog(db, blog_id, blog_data)
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    return blog


@router.delete("/blogs/{blog_id}")
def remove_blog(blog_id: int, db: Session = Depends(get_db)):
    blog = delete_blog(db, blog_id)
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    return {"message": "Blog deleted successfully"}
