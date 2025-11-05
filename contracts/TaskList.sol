// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract TaskList {
    enum Status { Pending, InProgress, Completed }

    struct Task {
        uint256 id;
        string title;
        uint8 priority;
        Status status;
        uint64 createdAt;
        bool exists;
    }

    mapping(address => Task[]) private tasksByUser;
    mapping(address => uint256) private nextId;

    event TaskAdded(address indexed user, uint256 indexed id, string title, uint8 priority, Status status, uint64 createdAt);
    event TaskUpdated(address indexed user, uint256 indexed id, string newTitle, uint8 newPriority);
    event TaskDeleted(address indexed user, uint256 indexed id);
    event TaskStatusChanged(address indexed user, uint256 indexed id, Status newStatus);

    function addTask(string calldata title, uint8 priority) external {
        require(priority >= 1 && priority <= 5, "prio");
        uint256 id = nextId[msg.sender];
        nextId[msg.sender] = id + 1;
        Task memory t = Task({
            id: id,
            title: title,
            priority: priority,
            status: Status.Pending,
            createdAt: uint64(block.timestamp),
            exists: true
        });
        if (tasksByUser[msg.sender].length == id) {
            tasksByUser[msg.sender].push(t);
        } else {
            while (tasksByUser[msg.sender].length < id) {
                tasksByUser[msg.sender].push();
            }
            if (tasksByUser[msg.sender].length == id) {
                tasksByUser[msg.sender].push(t);
            } else {
                tasksByUser[msg.sender][id] = t;
            }
        }
        emit TaskAdded(msg.sender, id, title, priority, Status.Pending, uint64(block.timestamp));
    }

    function updateTask(uint256 id, string calldata newTitle, uint8 newPriority) external {
        require(newPriority >= 1 && newPriority <= 5, "prio");
        require(id < tasksByUser[msg.sender].length, "id");
        Task storage t = tasksByUser[msg.sender][id];
        require(t.exists, "x");
        t.title = newTitle;
        t.priority = newPriority;
        emit TaskUpdated(msg.sender, id, newTitle, newPriority);
    }

    function setStatus(uint256 id, Status newStatus) external {
        require(id < tasksByUser[msg.sender].length, "id");
        Task storage t = tasksByUser[msg.sender][id];
        require(t.exists, "x");
        t.status = newStatus;
        emit TaskStatusChanged(msg.sender, id, newStatus);
    }

    function deleteTask(uint256 id) external {
        require(id < tasksByUser[msg.sender].length, "id");
        Task storage t = tasksByUser[msg.sender][id];
        require(t.exists, "x");
        t.exists = false;
        emit TaskDeleted(msg.sender, id);
    }

    function getTask(address user, uint256 id) external view returns (Task memory) {
        require(id < tasksByUser[user].length, "id");
        return tasksByUser[user][id];
    }

    function getTasksCount(address user) external view returns (uint256) {
        return tasksByUser[user].length;
    }

    function listTasks(
        address user,
        uint256 offset,
        uint256 limit,
        bool usePriority,
        uint8 priority,
        bool useStatus,
        Status statusFilter
    ) external view returns (Task[] memory page, uint256 total) {
        if (usePriority) { require(priority >= 1 && priority <= 5, "prio"); }
        Task[] storage arr = tasksByUser[user];
        total = arr.length;
        if (offset >= total) return (new Task[](0), total);
        uint256 end = offset + limit;
        if (end > total) end = total;

        Task[] memory temp = new Task[](end - offset);
        uint256 j = 0;
        for (uint256 i = offset; i < end; i++) {
            Task storage t = arr[i];
            if (!t.exists) continue;
            if (usePriority && t.priority != priority) continue;
            if (useStatus && t.status != statusFilter) continue;
            temp[j++] = t;
        }
        page = new Task[](j);
        for (uint256 k = 0; k < j; k++) page[k] = temp[k];
    }
}
