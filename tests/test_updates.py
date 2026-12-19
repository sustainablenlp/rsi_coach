"""Regression coverage for no-op updates and explicit area edits."""

import unittest
from contextlib import nullcontext
from unittest.mock import Mock, patch

import recruiting
import study


OPPORTUNITY = {"company": "Acme", "role": "Engineer", "job_url": "", "status": "Researching", "notes": ""}
MATERIAL = {"title": "Example", "url": "https://example.test", "category": "ML", "confidence": "Low"}


class UpdateTests(unittest.TestCase):
    def test_identical_material_update_does_not_write(self):
        cursor = Mock()
        row = {**study.validate_material(MATERIAL), "id": 1, "updated_at": "original"}
        cursor.fetchone.return_value = row
        with patch.object(study, "database_cursor", return_value=nullcontext(cursor)):
            self.assertEqual(study.update_material(1, MATERIAL), row)
        cursor.execute.assert_called_once()
        self.assertIn("FOR UPDATE", cursor.execute.call_args.args[0])

    def test_partial_material_update_preserves_newer_fields_on_retry(self):
        cursor = Mock()
        current = {**study.validate_material(MATERIAL), "id": 1, "notes": "Newer notes", "updated_at": "original"}
        updated = {**current, "confidence": "High", "updated_at": "changed"}
        cursor.fetchone.side_effect = [current, updated, updated]
        with patch.object(study, "database_cursor", return_value=nullcontext(cursor)):
            self.assertEqual(study.update_material(1, {"confidence": "High"}), updated)
            self.assertEqual(study.update_material(1, {"confidence": "High"}), updated)
        writes = [call.args[1] for call in cursor.execute.call_args_list if call.args[0].startswith("UPDATE")]
        self.assertEqual(writes, [("Example", "https://example.test", "ML", "", "Newer notes", "High", 1)])

    def test_omitted_empty_or_unchanged_details_do_not_write(self):
        for edits in ({}, {"details": {}}, {"details": {"Location": " NYC "}}):
            with self.subTest(edits=edits):
                cursor = Mock()
                cursor.fetchone.return_value = {**OPPORTUNITY, "id": 1, "updated_at": "original"}
                cursor.fetchall.side_effect = [[{"area": "Location", "value": "NYC"}], []]
                with patch.object(recruiting, "database_cursor", return_value=nullcontext(cursor)):
                    result = recruiting.update_opportunity(1, {**OPPORTUNITY, **edits})
                self.assertEqual(result["details"], {"Location": "NYC"})
                self.assertEqual(result["updated_at"], "original")
                self.assertTrue(all(call.args[0].startswith("SELECT") for call in cursor.execute.call_args_list))

    def test_clearing_one_area_preserves_the_other(self):
        cursor = Mock()
        current = {**OPPORTUNITY, "id": 1, "status": "Offer", "notes": "Changed in another tab"}
        cursor.fetchone.side_effect = [
            {**current, "updated_at": "original"},
            {**current, "updated_at": "changed"},
            {**current, "updated_at": "changed"},
        ]
        culture = {"area": "Culture", "value": "Collaborative"}
        cursor.fetchall.side_effect = [[culture, {"area": "Location", "value": "NYC"}], [culture], [], [culture], []]
        edit = {"details": {"Location": ""}}
        with patch.object(recruiting, "database_cursor", return_value=nullcontext(cursor)):
            result = recruiting.update_opportunity(1, edit)
            retry = recruiting.update_opportunity(1, edit)
        self.assertEqual(result["details"], {"Culture": "Collaborative"})
        self.assertEqual(result["updated_at"], "changed")
        self.assertEqual(retry, result)
        updates = [call.args[1] for call in cursor.execute.call_args_list if call.args[0].startswith("UPDATE")]
        self.assertEqual(updates, [("Acme", "Engineer", "", "Offer", "Changed in another tab", 1)])
        deletes = [call.args for call in cursor.execute.call_args_list if call.args[0].startswith("DELETE")]
        self.assertEqual(deletes, [("DELETE FROM recruiting_details WHERE opportunity_id = %s AND area = %s", (1, "Location"))])
