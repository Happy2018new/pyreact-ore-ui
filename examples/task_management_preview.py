# -*- coding: utf-8 -*-
"""Open the task management example in the offline Pyreact headless viewer."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import headless_live_viewer as viewer


class TaskManagementViewer(viewer.HeadlessViewerController):
    def _mount_viewer_host(self):
        sys.modules.pop("task_management_ui", None)
        from task_management_ui import TaskManagementDemo

        tasks = [
            {
                "id": "daily_wood",
                "category": "daily",
                "title": u"收集 64 个橡木原木",
                "description": u"在任意世界中收集橡木原木。",
                "progressText": u"28 / 64",
                "rewardText": u"120 经验",
                "action": "accept",
            },
            {
                "id": "daily_crops",
                "category": "daily",
                "title": u"收获 20 株小麦",
                "description": u"收获成熟的小麦并带回背包。",
                "progressText": u"20 / 20",
                "rewardText": u"80 经验",
                "action": "claim",
            },
            {
                "id": "weekly_explore",
                "category": "weekly",
                "title": u"探索 5 种生物群系",
                "description": u"本周探索不同的地形与生态环境。",
                "progressText": u"3 / 5",
                "rewardText": u"400 经验",
                "action": "accept",
            },
        ]

        def ignore_action(_task=None):
            pass

        self._hl.push_element(
            TaskManagementDemo(
                tasks=tasks,
                onBack=ignore_action,
                onAccept=ignore_action,
                onClaim=ignore_action,
            ),
            settle_frames=2,
        )


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8777
    viewer.BOARDS[:] = [("tasks", u"任务管理")]
    controller = TaskManagementViewer(initial_board="tasks")
    server = viewer.ReusableHTTPServer(("127.0.0.1", port), viewer.make_handler(controller))
    print("Task management preview ready at http://127.0.0.1:%d/" % port)
    sys.stdout.flush()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        controller.cleanup()


if __name__ == "__main__":
    main()
