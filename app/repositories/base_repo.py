class BaseRepository:
    def __init__(self, session, model):
        self.session = session
        self.model = model

    def add(self, obj):
        self.session.add(obj)
        self.session.commit()

    def delete(self, obj):
        self.session.delete(obj)
        self.session.commit()

    def update(self, obj):
        self.session.merge(obj)
        self.session.commit()
        self.session.refresh(obj)

    def get_all(self):
        return self.session.query(self.model).all()
    def get_by_id(self, id):
        return self.session.get(self.model, id)
