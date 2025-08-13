from koneksi.db import get_connection

def update_slot_status(slot_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT status FROM slot_parkir WHERE id = %s", (slot_id,))
    row = cursor.fetchone()
    if row:
        status_baru = 'Kosong' if row[0] == 'Terisi' else 'Terisi'
        cursor.execute("UPDATE slot_parkir SET status = %s WHERE id = %s", (status_baru, slot_id))
        conn.commit()

    cursor.close()
    conn.close()
