const { ethers } = require("hardhat");

async function main() {
  const TaskList = await ethers.getContractFactory("TaskList");
  const taskList = await TaskList.deploy();
  await taskList.waitForDeployment();
  const address = await taskList.getAddress();
  console.log("TaskList deployed to:", address);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
