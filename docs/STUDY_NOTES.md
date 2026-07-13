# Blog API - Study Notes

A revision reference for how this project works and the core concepts behind it.

---

## 1. The Big Picture: Layered Architecture

Every request flows through 4 layers, each with exactly ONE job:

HTTP Request
    -> routes/     : receives the request, calls the right service, returns the HTTP response
    -> schemas/    : validates the shape of incoming/outgoing data (Pydantic)
    -> services/   : the actual logic, talks to the database, makes decisions
    -> models/     : defines what the data looks like in the database (SQLAlchemy)

Rule of thumb: routes/ never touches the database directly. services/ never knows about HTTP.
Each layer only talks to the layer directly below it.

Analogy: routes/ = receptionist (takes the request, forwards it, relays the answer back).
services/ = the actual worker (does the real task).

---

## 2. Walking Through a Real Request: POST /blogs

1. Browser/Postman sends POST /blogs with title and content in the body
2. routes/blog.py receives it - the add_blog() function runs
3. FastAPI automatically validates the body against BlogCreate before the route body even runs.
   If title/content are missing -> automatic 422 error, route code never executes.
4. The route calls create_blog(db, blog_data) from services/blog.py
5. The service builds a new Blog object, stages it (db.add()), saves it (db.commit()),
   refreshes it to get the auto-generated id/created_at (db.refresh())
6. The service returns the saved blog back to the route
7. The route returns it, and FastAPI shapes it into JSON using BlogResponse

---

## 3. Key Files and What They Contain

### models/blog.py - the database table shape
- Class name singular (Blog = one row), table name plural (blogs = the collection)
- nullable=False = database-level enforcement that a field can't be empty
- DateTime (not text) so the database can correctly sort/filter/compare by real time

### schemas/blog.py - validation rules, 3 separate shapes
- BlogCreate: ALL required - nothing to "keep as is" on a new blog
- BlogUpdate: ALL optional - user only sends what they're changing
- BlogResponse: what gets sent BACK to the user; updated_at can be empty (never edited yet)
- from_attributes = True: allows reading .title off a SQLAlchemy OBJECT (dot notation),
  not just a dictionary

Why 3 separate schemas? Create/Update/Response each represent a different moment with
different rules - required vs optional, what the user sends vs what they receive.

### services/blog.py - the actual logic, 5 functions
- get_all_blogs(db): query all
- get_blog(db, blog_id): filter by id, .first() - returns None if not found
- create_blog(db, blog_data): build object, add(), commit(), refresh()
- update_blog(db, blog_id, blog_data): only overwrite fields that aren't None
- delete_blog(db, blog_id): find it, db.delete(), commit()

Critical bug pattern to remember: in update_blog, we check "if blog_data.title is not None"
before overwriting. If we skipped this check and the user only sent content, blog_data.title
would be None (Pydantic's default) - and unconditionally doing blog.title = blog_data.title
would silently wipe the title, even though the user never touched it.

### routes/blog.py - the HTTP layer
- Depends(get_db) = dependency injection - FastAPI calls get_db() before the route runs,
  and hands the result in as db
- The "if not blog: raise HTTPException(404)" pattern repeats in read/update/delete - this
  is where None (from services) gets translated into a proper HTTP error, since only
  routes/ is allowed to know about HTTP status codes

### database.py - connection handling
- yield (not return) pauses here, lets the route use db, then guarantees db.close() runs
  afterward - even if something crashes mid-request (finally)

---

## 4. Database Transaction Concepts

- db.add(obj): Stages a change in memory - nothing written to disk/DB yet
- db.commit(): Actually writes ALL staged changes permanently, as one atomic group
- db.refresh(obj): Re-fetches the object from the DB so Python knows auto-generated values
- db.delete(obj): Stages a deletion - still needs commit() to actually happen

Why add/commit are separate: lets you group multiple changes into one all-or-nothing
transaction. If you add() 3 objects and the 3rd fails validation before commit(), none of
them save - preventing a half-broken, inconsistent database state.

---

## 5. Common Errors We Hit (and what they taught us)

- "Attribute app not found": File wasn't actually saved to disk (VS Code showed it, disk
  didn't have it). Lesson: always check for the unsaved dot on tabs before running code.

- "ModuleNotFoundError: No module named app": Ran uvicorn from the wrong folder - imports
  say "from app.x", so Python's search path must start inside src/. Lesson: run
  "uvicorn app.main:app" from INSIDE src/, not the project root.

- "cannot access the file blog.db": Old uvicorn process still running and holding the file
  open. Lesson: check Get-Process, kill lingering Python processes before deleting DB files.

- "Uncaught SyntaxError: Unexpected token": Backticks in JS template literals got mangled
  going through PowerShell's terminal heredoc. Lesson: avoid backticks in code pasted
  through PowerShell - use string concatenation instead.

- Deleted blog's id got reused by a new one: SQLite doesn't guarantee never reusing ids
  unless told to. Lesson: add sqlite_autoincrement=True to the model's table_args.

---

## 6. Quick Self-Test Questions

1. Why does BlogCreate have no Optional fields, but BlogUpdate has all Optional?
2. What does from_attributes = True actually do, and why is it needed?
3. Why does the check "if blog_data.title is not None" matter in update_blog?
4. Why can't services/ raise an HTTPException directly (in terms of the layering rule)?
5. What's the difference between db.add() and db.commit()?
6. What does .first() return if no row matches the filter?
