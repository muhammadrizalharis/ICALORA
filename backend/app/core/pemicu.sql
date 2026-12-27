-- Catatan audit hanya bisa ditambah, juga bila ada kesalahan di kode aplikasi.
CREATE TRIGGER IF NOT EXISTS audit_tidak_diubah BEFORE UPDATE ON audit
BEGIN
  SELECT RAISE(ABORT, 'catatan audit tidak bisa diubah');
END;

CREATE TRIGGER IF NOT EXISTS audit_tidak_dihapus BEFORE DELETE ON audit
BEGIN
  SELECT RAISE(ABORT, 'catatan audit tidak bisa dihapus');
END;
