from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import Product
from database import session, engine
import database_models
from sqlalchemy.orm import Session


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
)
database_models.base.metadata.create_all(bind=engine)


@app.get("/")
def greet():
    return "welcome to vira  products"


products = [
    Product(id=1, name="laptop", description="high performance laptop", price=1000.0, quantity=5),
    Product(id=2, name="smartphone", description="latest model smartphone", price=800.0, quantity=10),
    Product(id=3, name="headphones", description="noise cancelling headphones", price=200.0, quantity=15),
    Product(id=4, name="monitor", description="4K UHD monitor", price=400.0, quantity=7),
    Product(id=5, name="keyboard", description="mechanical keyboard", price=150.0, quantity=20),
]

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db= session()
    count = db.query(database_models.Product).count()
    if count == 0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))
        db.commit()
init_db()

@app.get("/products", description="Get all products")
@app.get("/products/", description="Get all products with trailing slash")
def get_all_products(db: Session = Depends(get_db)):
    db_products = db.query(database_models.Product).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "price": p.price,
            "quantity": p.quantity,
        }
        for p in db_products
    ]

@app.get("/products/{id}")
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        return {
            "id": db_product.id,
            "name": db_product.name,
            "description": db_product.description,
            "price": db_product.price,
            "quantity": db_product.quantity,
        }
    return {"detail": "Product not found"}

@app.post("/products")
@app.post("/products/")
def add_product(product: Product, db: Session = Depends(get_db)):
    db_product = database_models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return {
        "id": db_product.id,
        "name": db_product.name,
        "description": db_product.description,
        "price": db_product.price,
        "quantity": db_product.quantity,
    }
    
@app.put("/products/{id}")
@app.put("/products/{id}/")
def update_product(id: int, product: Product, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if not db_product:
        return {"detail": "Product not found"}
    for key, value in product.model_dump().items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return {
        "id": db_product.id,
        "name": db_product.name,
        "description": db_product.description,
        "price": db_product.price,
        "quantity": db_product.quantity,
    }

@app.delete("/products/{id}")
@app.delete("/products/{id}/")
def delete_product(id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if not db_product:
        return {"detail": "Product not found"}
    db.delete(db_product)
    db.commit()
    return {"detail": "product deleted successfully"}