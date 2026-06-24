from database.db import get_connection


def save_feedback(
    question,
    answer,
    confidence,
    verification,
    hallucination,
    feedback
):

    conn = None

    try:
        conn = get_connection()

        cursor = conn.cursor()

        query = """
        INSERT INTO feedback
        (
            question,
            answer,
            confidence,
            verification,
            hallucination,
            feedback
        )
        VALUES
        (%s,%s,%s,%s,%s,%s)
        """

        values = (
            question,
            answer,
            confidence,
            verification,
            hallucination,
            feedback
        )

        cursor.execute(
            query,
            values
        )

        conn.commit()

        cursor.close()

    except Exception as e:
        raise RuntimeError(f"Failed to save feedback: {e}") from e

    finally:
        if conn and conn.is_connected():
            conn.close()
