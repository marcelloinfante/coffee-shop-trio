from sqladmin import ModelView

from app.models.user import User

from app.utils.encrypt_password import encrypt_password


class UserAdmin(ModelView, model=User):
    name = "Usuário"
    name_plural = "Usuários"
    icon = "fa-solid fa-user"

    column_list = [
        User.id,
        User.email,
        User.is_admin,
        User.first_name,
        User.last_name,
        User.created_at,
        User.updated_at,
    ]

    column_sortable_list = [
        User.id,
        User.email,
        User.is_admin,
        User.first_name,
        User.last_name,
        User.created_at,
        User.updated_at,
    ]

    column_searchable_list = [
        User.id,
        User.email,
        User.is_admin,
        User.first_name,
        User.last_name,
        User.created_at,
        User.updated_at,
    ]

    column_details_list = [
        User.id,
        User.email,
        User.is_admin,
        User.first_name,
        User.last_name,
        User.created_at,
        User.updated_at,
    ]

    form_columns = [
        User.is_admin,
        User.id,
        User.email,
        User.hashed_password,
        User.first_name,
        User.last_name,
    ]

    form_create_rules = [
        "email",
        "is_admin",
        "first_name",
        "last_name",
        "hashed_password",
    ]

    form_edit_rules = [
        "is_admin",
        "first_name",
        "last_name",
    ]

    column_labels = {User.hashed_password: "Password"}

    column_formatters = {}

    column_formatters_detail = {}

    async def on_model_change(self, data, model, is_created, request) -> None:
        if is_created:
            data["hashed_password"] = encrypt_password(data["hashed_password"])
