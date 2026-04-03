from fastapi import APIRouter, HTTPException, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi import status
from app.dependencies.session import SessionDep
from app.dependencies.auth import AuthDep
from app.models.todo import Todo
from sqlmodel import select
from . import router, templates


@router.get("/app", response_class=HTMLResponse)
async def user_home_view(
    request: Request,
    user: AuthDep,
    db: SessionDep
):
    todos = db.exec(select(Todo).where(Todo.user_id == user.id)).all()
    return templates.TemplateResponse(
        request=request,
        name="app.html",
        context={
            "user": user,
            "todos": todos
        }
    )


@router.post("/app/todos/create", response_class=HTMLResponse)
async def create_todo(
    request: Request,
    user: AuthDep,
    db: SessionDep,
    title: str = Form(...)
):
    todo = Todo(title=title, user_id=user.id)
    db.add(todo)
    db.commit()
    return RedirectResponse(url="/app", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/app/todos/{todo_id}/complete", response_class=HTMLResponse)
async def complete_todo(
    request: Request,
    todo_id: int,
    user: AuthDep,
    db: SessionDep
):
    todo = db.get(Todo, todo_id)
    if not todo or todo.user_id != user.id:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo.completed = not todo.completed
    db.add(todo)
    db.commit()
    return RedirectResponse(url="/app", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/app/todos/{todo_id}/delete", response_class=HTMLResponse)
async def delete_todo(
    request: Request,
    todo_id: int,
    user: AuthDep,
    db: SessionDep
):
    todo = db.get(Todo, todo_id)
    if not todo or todo.user_id != user.id:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return RedirectResponse(url="/app", status_code=status.HTTP_303_SEE_OTHER)