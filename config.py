class DevelopmentConfig: 
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:Houston1987!@localhost/mechanic_shop_db'
    BEBUG = True

class TestingConfig:
    pass

class ProductionConfig:
    pass