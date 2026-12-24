// 1. Two Sum
// Difficulty: Easy
// Link: https://leetcode.com/problems/two-sum/
// Time: O(n)
// Space: O(n)
// Video:

// Remember each number's index, and look for the number that completes the pair.
public class Solution
{
    public int[] TwoSum(int[] nums, int target)
    {
        var indexByNumber = new Dictionary<int, int>();

        for (int i = 0; i < nums.Length; i++)
        {
            if (indexByNumber.TryGetValue(target - nums[i], out int j))
            {
                return new[] { j, i };
            }

            indexByNumber[nums[i]] = i;
        }

        return Array.Empty<int>();
    }
}
