import os
from uuid import UUID

from dotenv import load_dotenv
from supabase import create_client
from fastmcp import FastMCP

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase credentials are missing")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
mcp = FastMCP("Supabase-CRUD-Server")


@mcp.tool()
def create_customer(name: str, email: str) -> dict:
    """Create a customer in Supabase."""
    if not name.strip() or not email.strip():
        return {"success": False, "error": "Name and email are required"}

    try:
        result = (
            supabase.table("customers")
            .insert({
                "name": name.strip(),
                "email": email.strip().lower()
            })
            .execute()
        )
        return {
            "success": True,
            "message": "Customer created",
            "data": result.data
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_customer(customer_id: str) -> dict:
    """Retrieve a customer by UUID."""
    try:
        UUID(customer_id)
        result = (
            supabase.table("customers")
            .select("*")
            .eq("id", customer_id)
            .limit(1)
            .execute()
        )
        if not result.data:
            return {"success": False, "message": "Customer not found"}
        return {"success": True, "data": result.data[0]}
    except ValueError:
        return {"success": False, "error": "Invalid customer UUID"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def update_customer(
    customer_id: str,
    name: str | None = None,
    email: str | None = None
) -> dict:
    """Update a customer's name and/or email."""
    try:
        UUID(customer_id)
        update_data = {}

        if name is not None:
            if not name.strip():
                return {"success": False, "error": "Name cannot be empty"}
            update_data["name"] = name.strip()

        if email is not None:
            if not email.strip():
                return {"success": False, "error": "Email cannot be empty"}
            update_data["email"] = email.strip().lower()

        if not update_data:
            return {"success": False, "error": "No update fields provided"}

        result = (
            supabase.table("customers")
            .update(update_data)
            .eq("id", customer_id)
            .execute()
        )
        if not result.data:
            return {"success": False, "message": "Customer not found"}

        return {
            "success": True,
            "message": "Customer updated",
            "data": result.data
        }
    except ValueError:
        return {"success": False, "error": "Invalid customer UUID"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def delete_customer(customer_id: str) -> dict:
    """Delete a customer by UUID."""
    try:
        UUID(customer_id)
        result = (
            supabase.table("customers")
            .delete()
            .eq("id", customer_id)
            .execute()
        )
        if not result.data:
            return {"success": False, "message": "Customer not found"}

        return {
            "success": True,
            "message": "Customer deleted",
            "data": result.data
        }
    except ValueError:
        return {"success": False, "error": "Invalid customer UUID"}
    except Exception as e:
        return {"success": False, "error": str(e)}


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=8000
    )
