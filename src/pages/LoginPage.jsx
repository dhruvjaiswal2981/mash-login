// LoginPage.jsx
import { useDynamicContext, DynamicWidget } from '@dynamic-labs/sdk-react';

const LoginPage = () => {
  const { user, isAuthenticated, handleLogOut } = useDynamicContext();

  return (
    <div className="min-h-screen flex items-center justify-center flex-col">
      <h1 className="text-2xl font-bold mb-4">Login / Signup with MetaMask</h1>

      <DynamicWidget />

      {isAuthenticated ? (
        <div className="mt-4 text-center">
          <p className="mb-2">Logged in as: {user?.email || user?.walletPublicKey}</p>
          <button
            onClick={handleLogOut}
            className="bg-red-500 text-white px-4 py-2 rounded"
          >
            Logout
          </button>
        </div>
      ) : (
        <p className="mt-4">Connect your wallet to login/signup</p>
      )}
    </div>
  );
};

export default LoginPage;
