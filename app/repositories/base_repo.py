class BaseRepository:

    __model__ = None  # To be defined in subclasses

    def __init__(self, session):
        self.session = session

    def add(self, obj):
        self.session.add(obj)
        self.session.commit()

    def delete(self, obj):
        self.session.delete(obj)
        self.session.commit()

    def update(self, obj):
        self.session.add(obj)   
        self.session.commit()
        self.session.refresh(obj)

    def get_all(self):
        return self.session.query(self.__model__).all()
    def get_by_id(self, id):
        return self.session.query(self.__model__).get(id)