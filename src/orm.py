from src.database import Base, engine, session_factory
from src.letterboxd import get_logs
from src.models import Account, Follow, User


class ORM:
    @staticmethod
    def create_tables():
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)

    @staticmethod
    def get_or_create_user(user_id, session):
        user = session.query(User).filter_by(id=user_id).one_or_none()
        if user is None:
            user = User(id=user_id)
            session.add(user)
            session.commit()
        return user

    @staticmethod
    def get_or_create_account(account_name, session):
        account = session.query(Account).filter_by(name=account_name).one_or_none()
        if account is None:
            last_log = get_logs(account_name)[0][0]
            account = Account(name=account_name, last_log=last_log)
            session.add(account)
            session.commit()
        return account

    def follow(self, user_id, account_name):
        with session_factory() as session:
            user = self.get_or_create_user(user_id, session)
            account = self.get_or_create_account(account_name, session)

            follow = (
                session.query(Follow)
                .filter(Follow.user == user.id, Follow.account == account.name)
                .one_or_none()
            )
            if follow is None:
                follow = Follow(user=user.id, account=account.name)
                session.add(follow)
                session.commit()
                return True
            else:
                return False

    def unfollow(self, user_id, account_name):
        with session_factory() as session:
            user = self.get_or_create_user(user_id, session)
            account = self.get_or_create_account(account_name, session)

            follow = (
                session.query(Follow)
                .filter(Follow.user == user.id, Follow.account == account.name)
                .one_or_none()
            )
            if follow is None:
                return False
            else:
                session.delete(follow)
                session.commit()
                return True

    def collect_accounts(self, user_id):
        with session_factory() as session:
            user = self.get_or_create_user(user_id, session)
            accounts = (
                session.query(Follow.account).filter(Follow.user == user.id).all()
            )
            return [account[0] for account in accounts]

    def update(self):
        result = {}

        with session_factory() as session:
            accounts = session.query(Account).all()
            for account in accounts:
                new_logs = []
                new_last_log = None
                for view_id, title, link in get_logs(account.name):
                    if view_id == account.last_log:
                        break
                    new_log = (account.name, title, link)
                    if new_last_log is None:
                        new_last_log = view_id
                    new_logs.append(new_log)

                if new_last_log is not None:
                    account.last_log = new_last_log
                    # logger.info(
                    #     f"UPDATED {account.name}; NEW LAST LOG = {new_last_log}"
                    # )

                    users = (
                        user[0]
                        for user in session.query(Follow.user)
                        .filter(Follow.account == account.name)
                        .all()
                    )

                    for user in users:
                        if user not in result:
                            result[user] = []
                        result[user].extend(log for log in reversed(new_logs))

            session.commit()

        return result


orm = ORM()
