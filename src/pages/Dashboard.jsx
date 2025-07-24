import { useDynamicContext } from '@dynamic-labs/sdk-react';

const Dashboard = () => {
  const { user, handleLogOut } = useDynamicContext();

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-4">Welcome to Dashboard</h1>
      <p><strong>Wallet Address:</strong> {user?.walletPublicKey}</p>
      {user?.email && <p><strong>Email:</strong> {user.email}</p>}

      <button
        onClick={handleLogOut}
        className="mt-6 bg-red-500 text-white px-4 py-2 rounded"
      >
        Logout
      </button>
    </div>
  );
};

export default Dashboard;
