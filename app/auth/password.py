from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def hash_password(password: str):
    """ Hash the user's password before storing it in the database. """
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    return password_hash.verify(plain_password, hashed_password)