"""기대값 뽑기 — 2022년 원본에서 딱 한 번 돌린 도구다. 기준점 뒤로는 돌리지 않는다.

  .venv/bin/python manage.py test tests.capture

tests/expected/*.json 을 새로 쓴다. 이름이 test*.py 가 아니라서 평소 `manage.py test`에는 잡히지 않는다.
"""
import json
import os

from tests import observe
from tests.support import BakeryTestCase, EXPECTED_DIR


class CaptureExpected(BakeryTestCase):
    def test_capture(self):
        os.makedirs(EXPECTED_DIR, exist_ok=True)
        for name in observe.ALL:
            value = getattr(observe, name)(self.client)
            with open(os.path.join(EXPECTED_DIR, name + '.json'), 'w', encoding='utf-8') as f:
                json.dump(value, f, ensure_ascii=False, indent=1, sort_keys=True)
                f.write('\n')
